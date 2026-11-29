// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    operations::{encode_query, terminal_credential},
    provider_fields::ProviderFields,
    task::valid_gid,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, MutationAttempt, MutationDefinition, Receipt, Rfc3339NanoTimestamp,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
    singledispatch::{DecisionKind, Fence, FenceError},
};
use serde_json::{Value, json};
use std::{
    collections::BTreeMap,
    time::{Duration, Instant, SystemTime},
};

pub(super) struct TaskWrite<O> {
    pub operation: &'static str,
    pub success: &'static str,
    pub not_found: &'static str,
    pub resource_path: &'static str,
    pub fields: &'static str,
    pub decode: fn(&ProviderFields, &str, O) -> Option<O>,
}

struct Response {
    status: u16,
    delay: f64,
    body: Result<Vec<u8>, FailureKind>,
}

impl<O: Clone> TaskWrite<O> {
    pub fn invoke(
        &self,
        client: &Client,
        call: &Call<'_>,
        definition: MutationDefinition,
        echo: O,
        request: Option<(String, Value)>,
    ) -> MutationAttempt<O> {
        let Some((path, body)) = request else {
            return MutationAttempt::branch(
                "defect",
                echo,
                Receipt::default(),
                Some(self.failure(FailureKind::Validation, "Invalid Asana input")),
            );
        };
        let deadline = Instant::now() + Duration::from_secs(25);
        let Ok(fence) = Fence::new_requiring_dispatch_checkpoint(
            call,
            definition.step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return MutationAttempt::branch(
                "defect",
                echo,
                Receipt::default(),
                Some(self.failure(FailureKind::LocalDefect, "Missing Asana Step attempt")),
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return self.retry(FailureKind::Availability, 0.0);
        }
        let saved_id = decision
            .marker
            .as_ref()
            .map(|marker| marker.provider_id.as_str())
            .unwrap_or_default();
        let receipt = Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: "asana".into(),
            observed_at: Rfc3339NanoTimestamp::now_utc(),
            ..Default::default()
        };
        if !saved_id.is_empty() && !valid_gid(saved_id) {
            return self.uncertain(echo, receipt, FailureKind::Protocol);
        }
        if saved_id.is_empty() && decision.kind == DecisionKind::ReadBackRequired {
            return self.uncertain(echo, receipt, FailureKind::Transport);
        }
        let prior = decision.prior_send_upper_bound;
        let token = match client.credentials.resolve(call) {
            Ok(value)
                if !value.reveal().is_empty()
                    && providerhttp::is_header_safe_credential(value.reveal()) =>
            {
                value
            }
            failed => {
                let terminal = failed.err().is_none_or(|error| terminal_credential(&error));
                if prior > 0 || !saved_id.is_empty() || decision.kind != DecisionKind::SendAllowed {
                    if terminal {
                        return self.uncertain(
                            echo,
                            Receipt::default(),
                            FailureKind::Authentication,
                        );
                    }
                } else if fence.record_not_sent().is_err() {
                    return self.retry(FailureKind::Availability, 0.0);
                }
                if terminal {
                    return MutationAttempt::branch(
                        "defect",
                        echo,
                        Receipt::default(),
                        Some(self.failure(
                            FailureKind::Authentication,
                            "Asana credentials are unavailable or unsafe",
                        )),
                    );
                }
                return self.retry(FailureKind::Availability, 0.0);
            }
        };
        let token = token.reveal();
        let query = encode_query(BTreeMap::from([("opt_fields", self.fields.to_owned())]));
        if !saved_id.is_empty() {
            let receipt = Receipt {
                provider_object_id: saved_id.to_owned(),
                ..receipt
            };
            if deadline.saturating_duration_since(Instant::now()) < Duration::from_millis(2500) {
                return self.retry(FailureKind::Transport, 0.0);
            }
            let url = format!(
                "{}{}/{saved_id}?{query}",
                client.endpoint, self.resource_path
            );
            let response = exchange(client, authorized("GET", url, token), deadline, token);
            return self.read_back(response, saved_id, echo, receipt);
        }
        if deadline.saturating_duration_since(Instant::now()) < Duration::from_millis(2500) {
            if decision.kind == DecisionKind::SendAllowed && fence.record_not_sent().is_err() {
                return self.retry(FailureKind::Availability, 0.0);
            }
            return self.retry(FailureKind::Transport, 0.0);
        }
        let request = authorized("POST", format!("{}{path}?{query}", client.endpoint), token)
            .header("Content-Type", "application/json")
            .body(json!({"data":body}).to_string().into_bytes());
        let response = match fence.dispatch(|write_deadline| {
            exchange(client, request, write_deadline.min(deadline), token)
        }) {
            Ok(result) => result,
            Err(FenceError::DispatchNotAllowed) if prior > 0 => {
                return self.uncertain(echo, Receipt::default(), FailureKind::LocalDefect);
            }
            Err(FenceError::DispatchNotAllowed) => {
                return MutationAttempt::branch(
                    "defect",
                    echo,
                    Receipt::default(),
                    Some(self.failure(FailureKind::LocalDefect, "Dispatch was not allowed")),
                );
            }
            Err(_) => return self.retry(FailureKind::Availability, 0.0),
        };
        let unknown_kind = match response {
            Err(error) if error.is_provably_not_sent() => {
                return self.retry_without_send(&fence, FailureKind::Transport, 0.0);
            }
            Err(_) => FailureKind::Transport,
            Ok(response) if (200..300).contains(&response.status) => {
                return self.accepted(response.body, &fence, echo, receipt);
            }
            Ok(response) if response.status == 429 || response.status == 503 => {
                return self.retry_without_send(
                    &fence,
                    if response.status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    response.delay,
                );
            }
            Ok(response)
                if response.body.is_ok()
                    && matches!(
                        response.status,
                        400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
                    ) =>
            {
                let kind = match response.status {
                    400 => FailureKind::Validation,
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    404 => FailureKind::NotFound,
                    _ => FailureKind::ProviderRejection,
                };
                if prior > 0 {
                    return self.uncertain(echo, receipt, kind);
                }
                if fence.record_can_resend().is_err() {
                    return self.retry(FailureKind::Availability, 0.0);
                }
                let branch = if response.status == 404 {
                    self.not_found
                } else {
                    "providerRejected"
                };
                return MutationAttempt::branch(
                    branch,
                    echo,
                    receipt,
                    Some(self.failure(kind, "Asana refused the write")),
                );
            }
            Ok(_) => FailureKind::Availability,
        };
        if prior + 1 < call.max_sends() {
            self.retry(unknown_kind, 0.0)
        } else {
            self.uncertain(echo, receipt, unknown_kind)
        }
    }
    fn accepted(
        &self,
        body: Result<Vec<u8>, FailureKind>,
        fence: &Fence<'_>,
        echo: O,
        receipt: Receipt,
    ) -> MutationAttempt<O> {
        let bytes = match body {
            Ok(bytes) => bytes,
            Err(kind) => return self.uncertain(echo, receipt, kind),
        };
        let Some((row, id)) = resource(&bytes) else {
            return self.uncertain(echo, receipt, FailureKind::Protocol);
        };
        if let Some(output) = (self.decode)(&row, &id, echo.clone()) {
            // Losing the checkpoint cannot invalidate the confirmed provider result.
            let _ = fence.record_provider_id(&id);
            return MutationAttempt::branch(
                self.success,
                output,
                Receipt {
                    provider_object_id: id,
                    ..receipt
                },
                None,
            );
        }
        if fence.record_provider_id(&id).is_ok() {
            self.retry(FailureKind::Protocol, 0.0)
        } else {
            self.uncertain(echo, receipt, FailureKind::Protocol)
        }
    }

    fn read_back(
        &self,
        response: Result<Response, ProviderHttpError>,
        id: &str,
        echo: O,
        receipt: Receipt,
    ) -> MutationAttempt<O> {
        let Ok(response) = response else {
            return self.retry(FailureKind::Transport, 0.0);
        };
        match response.status {
            429 => return self.retry(FailureKind::RateLimit, response.delay),
            408 | 500..=u16::MAX => return self.retry(FailureKind::Availability, response.delay),
            200..=299 => {}
            _ => return self.uncertain(echo, receipt, FailureKind::Protocol),
        }
        match response.body {
            Err(FailureKind::Transport) => self.retry(FailureKind::Transport, 0.0),
            Ok(bytes) => {
                if let Some((row, actual)) = resource(&bytes)
                    && actual == id
                    && let Some(output) = (self.decode)(&row, id, echo.clone())
                {
                    MutationAttempt::branch(self.success, output, receipt, None)
                } else {
                    self.uncertain(echo, receipt, FailureKind::Protocol)
                }
            }
            Err(_) => self.uncertain(echo, receipt, FailureKind::Protocol),
        }
    }
    fn retry_without_send(
        &self,
        fence: &Fence<'_>,
        kind: FailureKind,
        delay: f64,
    ) -> MutationAttempt<O> {
        self.retry(
            if fence.record_can_resend().is_ok() {
                kind
            } else {
                FailureKind::Availability
            },
            delay,
        )
    }
    fn failure(&self, kind: FailureKind, message: &str) -> Failure {
        Failure::new(kind, "asana", self.operation, message)
    }
    fn retry(&self, kind: FailureKind, delay: f64) -> MutationAttempt<O> {
        MutationAttempt::retry(
            self.failure(kind, "The Asana operation must be retried"),
            delay,
        )
    }
    fn uncertain(&self, echo: O, receipt: Receipt, kind: FailureKind) -> MutationAttempt<O> {
        MutationAttempt::uncertain(
            echo,
            self.failure(kind, "The Asana write could not be confirmed"),
            receipt,
        )
    }
}

fn resource(bytes: &[u8]) -> Option<(ProviderFields, String)> {
    let root: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let row: ProviderFields = root.read("data")?;
    let id: String = row.read("gid")?;
    valid_gid(&id).then_some((row, id))
}
fn authorized(method: &str, url: String, token: &str) -> ProviderHttpRequest {
    ProviderHttpRequest::new(method, url)
        .header("Accept", "application/json")
        .header("Authorization", format!("Bearer {token}"))
}
fn exchange(
    client: &Client,
    request: ProviderHttpRequest,
    deadline: Instant,
    token: &str,
) -> Result<Response, ProviderHttpError> {
    let mut response = client.http.send_traced_before(&request, deadline)?;
    let status = response.status();
    let delay = providerhttp::parse_retry_after(
        response.headers().get("Retry-After").unwrap_or(""),
        SystemTime::now(),
    );
    let success = (200..300).contains(&status);
    let limit = if success {
        client.max_response_bytes
    } else {
        providerhttp::MAX_ERROR_BODY_BYTES
    };
    let body = providerhttp::read_bounded_body(&mut response, limit)
        .map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => FailureKind::ResponseTooLarge,
            _ => FailureKind::Transport,
        })
        .and_then(|bytes| {
            if success
                && bytes
                    .windows(token.len())
                    .any(|part| part == token.as_bytes())
            {
                Err(FailureKind::Protocol)
            } else {
                Ok(bytes)
            }
        });
    Ok(Response {
        status,
        delay,
        body,
    })
}
