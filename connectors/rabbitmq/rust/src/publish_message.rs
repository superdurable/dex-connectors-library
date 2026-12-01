// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, fields::Fields, generated_definitions, path_segment, valid_identity};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};
use std::{sync::Arc, time::SystemTime};

/// One UTF-8 message and the RabbitMQ exchange used to route it.
#[derive(Default, Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct PublishMessageInput {
    /// Virtual host containing the exchange.
    pub virtual_host: String,
    /// Exchange name. Empty selects the default exchange.
    pub exchange: String,
    /// Routing key passed to the exchange.
    pub routing_key: String,
    /// UTF-8 message payload, up to one MiB.
    pub payload: String,
}
/// RabbitMQ's routing acknowledgement.
#[derive(Default, Debug, Clone, Serialize, Deserialize)]
pub struct PublishedMessage {
    /// True when at least one queue accepted the message.
    pub routed: bool,
}
/// Publish with a durable limit on possible sends.
pub struct PublishMessageOperation(pub(crate) Arc<Client>);
impl Mutation for PublishMessageOperation {
    type Input = PublishMessageInput;
    type Output = PublishedMessage;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::PublishMessage::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "rabbitmq", "publishMessage", message);
        let rejected = |branch, kind, message| {
            MutationAttempt::branch(
                branch,
                PublishedMessage::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message, delay| MutationAttempt::retry(failure(kind, message), delay);
        if !valid_identity(&input.virtual_host)
            || !valid_identity(&input.routing_key)
            || input.exchange.len() > 255
            || input.payload.len() > 1 << 20
        {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid RabbitMQ publish input",
            );
        }
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return rejected(
                "defect",
                FailureKind::LocalDefect,
                "RabbitMQ dispatch checkpoint unavailable",
            );
        };
        let decision = fence.decide();
        let uncertain = || {
            MutationAttempt::uncertain(
                PublishedMessage::default(),
                failure(
                    FailureKind::Transport,
                    "RabbitMQ publish outcome unconfirmed",
                ),
                Receipt::default(),
            )
        };
        match decision.kind {
            DecisionKind::FailClosed => {
                return retry(
                    FailureKind::Availability,
                    "RabbitMQ dispatch checkpoint could not be trusted",
                    0.0,
                );
            }
            DecisionKind::ReadBackRequired => return uncertain(),
            DecisionKind::SendAllowed | DecisionKind::ReadBackThenResendAllowed => {}
        }
        let prior = decision.prior_send_upper_bound;
        let unknown = || {
            if prior + 1 < call.max_sends() {
                retry(
                    FailureKind::Transport,
                    "RabbitMQ publish outcome unknown",
                    0.0,
                )
            } else {
                uncertain()
            }
        };
        let path = format!(
            "/api/exchanges/{}/{}/publish",
            path_segment(&input.virtual_host),
            path_segment(&input.exchange)
        );
        let Ok(request) = self.0.request(call, "POST", &path) else {
            return if prior > 0 {
                unknown()
            } else {
                rejected(
                    "defect",
                    FailureKind::Authentication,
                    "RabbitMQ credentials unavailable",
                )
            };
        };
        let body = serde_json::json!({"properties":{},"routing_key":input.routing_key,"payload":input.payload,"payload_encoding":"string"});
        let request = request
            .header("Content-Type", "application/json")
            .body(body.to_string().into_bytes());
        let mut response = match fence
            .dispatch(|deadline| self.0.http.send_traced_before(&request, deadline))
        {
            Err(_) => return retry(FailureKind::Transport, "RabbitMQ message was not sent", 0.0),
            Ok(Err(error)) if error.is_provably_not_sent() && fence.record_can_resend().is_ok() => {
                return retry(
                    FailureKind::Transport,
                    "RabbitMQ was unreachable before sending",
                    0.0,
                );
            }
            Ok(Err(_)) => return unknown(),
            Ok(Ok(response)) => response,
        };
        let status = response.status();
        let checkpoint_error = || {
            retry(
                FailureKind::Availability,
                "RabbitMQ retry checkpoint unavailable",
                0.0,
            )
        };
        if matches!(status, 429 | 503) {
            if fence.record_can_resend().is_err() {
                return checkpoint_error();
            }
            let after = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "RabbitMQ temporarily refused the message",
                after,
            );
        }
        if status == 408 || status >= 500 {
            return unknown();
        }
        let Ok(bytes) = providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes)
        else {
            return unknown();
        };
        let Ok(fields) = serde_json::from_str::<Fields>(&String::from_utf8_lossy(&bytes)) else {
            return unknown();
        };
        if status != 200 {
            if !matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
                || !definite_refusal(fields)
            {
                return unknown();
            }
            if fence.record_can_resend().is_err() {
                return checkpoint_error();
            }
            return if prior > 0 {
                unknown()
            } else {
                rejected(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "RabbitMQ rejected the message",
                )
            };
        }
        let mut routed = None;
        for (key, value) in fields.0 {
            if key.eq_ignore_ascii_case("routed") {
                let Ok(flag) = serde_json::from_str::<Option<bool>>(value.get()) else {
                    return unknown();
                };
                routed = flag;
            }
        }
        match routed {
            Some(false) if prior > 0 => unknown(),
            Some(routed) => MutationAttempt::branch(
                if routed { "published" } else { "unroutable" },
                PublishedMessage { routed },
                Receipt::default(),
                None,
            ),
            None => unknown(),
        }
    }
}
fn definite_refusal(fields: Fields) -> bool {
    let mut rejected = false;
    for (key, value) in fields.0 {
        if key.eq_ignore_ascii_case("error") && value.get() != "null" {
            let Ok(reason) = serde_json::from_str::<String>(value.get()) else {
                return false;
            };
            rejected = !reason.is_empty();
        }
    }
    rejected
}
/// Construct a bounded publish Step with the supplied branch targets.
pub fn new_publish_message_step<I>(
    config: MutationStepConfig<I, PublishMessageOperation>,
) -> Result<MutationStep<I, PublishMessageOperation>, ValidationError> {
    if config.connection.provider != "rabbitmq" {
        return Err(ValidationError::new("RabbitMQ provider differs"));
    }
    MutationStep::new(config)
}
