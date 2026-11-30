// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, SendMessageInput, SentMessage, generated_definitions, mailbox_pages::Fields,
    message_form,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError},
    singledispatch::{DecisionKind, Fence},
};
use std::{sync::Arc, time::SystemTime};

/// Queue one message with a durable limit on possible sends.
pub struct SendMessageOperation(pub(crate) Arc<Client>);

fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "mailgun", "sendMessage", message)
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> MutationAttempt<SentMessage> {
    MutationAttempt::retry(failure(kind, message), delay)
}
fn accepted(receipt: Receipt, id: String) -> MutationAttempt<SentMessage> {
    MutationAttempt::branch(
        "sent",
        SentMessage { id: id.clone() },
        Receipt {
            provider_object_id: id,
            ..receipt
        },
        None,
    )
}

impl Mutation for SendMessageOperation {
    type Input = SendMessageInput;
    type Output = SentMessage;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendMessage::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<SentMessage> {
        let defect = |kind, message, receipt| {
            MutationAttempt::branch(
                "defect",
                SentMessage::default(),
                receipt,
                Some(failure(kind, message)),
            )
        };
        let Some(fields) = message_form::fields(input) else {
            return defect(
                FailureKind::Validation,
                "Invalid message",
                Receipt::default(),
            );
        };
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return defect(
                FailureKind::LocalDefect,
                "Invalid dispatch checkpoint",
                Receipt::default(),
            );
        };
        let receipt = Receipt {
            call_id: call.id.clone(),
            provider: "mailgun".into(),
            ..Receipt::default()
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Transport,
                "Send checkpoint cannot be trusted",
                0.0,
            );
        }
        if let Some(marker) = decision.marker
            && !marker.provider_id.is_empty()
        {
            return accepted(receipt, marker.provider_id);
        }
        let uncertain = |kind, message| {
            MutationAttempt::uncertain(
                SentMessage::default(),
                failure(kind, message),
                receipt.clone(),
            )
        };
        if decision.kind == DecisionKind::ReadBackRequired {
            return uncertain(FailureKind::Transport, "Message may already be queued");
        }
        let prior = decision.prior_send_upper_bound;
        let unknown = |kind, delay| {
            if prior + 1 < call.max_sends() {
                retry(kind, "Message delivery unconfirmed", delay)
            } else {
                uncertain(kind, "Message delivery unconfirmed")
            }
        };
        let checkpoint_unavailable = || {
            retry(
                FailureKind::Availability,
                "Send checkpoint unavailable",
                0.0,
            )
        };
        let Some((content_type, body)) = message_form::encode(fields) else {
            return defect(
                FailureKind::LocalDefect,
                "Message could not be encoded",
                receipt,
            );
        };
        let send = fence.dispatch(|deadline| {
            let key = self.0.resolve_key(call)?;
            let request = self
                .0
                .request("POST", &format!("/v3/{}/messages", input.domain_name), &key)
                .header("Content-Type", content_type)
                .body(body);
            Ok::<_, FailureKind>(self.0.http.send_traced_before(&request, deadline))
        });
        let mut response = match send {
            Err(_) => return checkpoint_unavailable(),
            Ok(Err(kind)) => {
                return if prior > 0 {
                    uncertain(kind, "Mailgun credentials unavailable")
                } else {
                    defect(kind, "Mailgun credentials unavailable", receipt)
                };
            }
            Ok(Ok(Err(error))) if error.is_provably_not_sent() => {
                return if fence.record_can_resend().is_ok() {
                    retry(
                        FailureKind::Transport,
                        "Mailgun send did not reach the provider",
                        0.0,
                    )
                } else {
                    checkpoint_unavailable()
                };
            }
            Ok(Ok(Err(_))) => return unknown(FailureKind::Transport, 0.0),
            Ok(Ok(Ok(response))) => response,
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if matches!(status, 429 | 503) {
            if fence.record_can_resend().is_err() {
                return checkpoint_unavailable();
            }
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Mailgun temporarily refused the send",
                delay,
            );
        }
        let bytes = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes)
        {
            Ok(bytes) => bytes,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return retry(
                    FailureKind::ResponseTooLarge,
                    "Send response exceeded the limit",
                    0.0,
                );
            }
            Err(_) => return unknown(FailureKind::Transport, delay),
        };
        if matches!(status, 200 | 202) {
            let Some(id) = confirmed_id(&bytes) else {
                return unknown(FailureKind::Protocol, 0.0);
            };
            if fence.record_provider_id(&id).is_err() {
                return checkpoint_unavailable();
            }
            return accepted(receipt, id);
        }
        if refuses(status, &bytes) {
            if prior > 0 {
                return uncertain(FailureKind::ProviderRejection, "Mailgun rejected a resend");
            }
            if fence.record_can_resend().is_err() {
                return checkpoint_unavailable();
            }
            return MutationAttempt::branch(
                "providerRejected",
                SentMessage::default(),
                receipt,
                Some(failure(
                    FailureKind::ProviderRejection,
                    "Mailgun rejected the message",
                )),
            );
        }
        unknown(FailureKind::Transport, delay)
    }
}
fn confirmed_id(bytes: &[u8]) -> Option<String> {
    let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let mut id = String::new();
    for (name, raw) in fields.0 {
        if crate::mailbox_pages::field_name(&name) == "id" && raw.get() != "null" {
            id = serde_json::from_str(raw.get()).ok()?;
        }
    }
    ((3..=255).contains(&id.len())
        && id.starts_with('<')
        && id.ends_with('>')
        && !id.contains(['\r', '\n']))
    .then_some(id)
}
fn refuses(status: u16, bytes: &[u8]) -> bool {
    use serde_json::value::RawValue;
    use std::collections::HashMap;
    if !matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) {
        return false;
    }
    let Ok(fields) =
        serde_json::from_str::<HashMap<String, Box<RawValue>>>(&String::from_utf8_lossy(bytes))
    else {
        return false;
    };
    let raw = |key: &str| fields.get(key).map_or("", |value| value.get());
    !["success", "accepted"].iter().any(|key| raw(key) == "true")
        && ["id", "content", "data"]
            .iter()
            .all(|key| matches!(raw(key), "" | "null" | "{}"))
        && ["error", "errors", "message"]
            .iter()
            .any(|key| !matches!(raw(key), "" | "null" | "\"\"" | "[]" | "{}"))
}
/// Bind the bounded message send and its branch targets to the named Mailgun connection.
pub fn new_send_message_step<I>(
    config: MutationStepConfig<I, SendMessageOperation>,
) -> Result<MutationStep<I, SendMessageOperation>, ValidationError> {
    if config.connection.provider != "mailgun" {
        return Err(ValidationError::new("Mailgun provider differs"));
    }
    MutationStep::new(config)
}
