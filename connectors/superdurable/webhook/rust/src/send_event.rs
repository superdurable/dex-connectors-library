// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, credentials, generated_definitions};
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp,
    ValidationError,
    providerhttp::{self, ProviderHttpRequest},
};
use hmac::{Hmac, Mac};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use sha2::Sha256;
use std::{sync::Arc, time::UNIX_EPOCH};

/// JSON event to deliver without reformatting its payload before signing.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct SendEventInput {
    /// Complete JSON value, including explicit JSON null. A missing field selects defect.
    #[serde(
        default,
        deserialize_with = "present_payload",
        skip_serializing_if = "Option::is_none"
    )]
    pub payload: Option<Box<RawValue>>,
}
fn present_payload<'de, D: serde::Deserializer<'de>>(
    source: D,
) -> Result<Option<Box<RawValue>>, D::Error> {
    Box::<RawValue>::deserialize(source).map(Some)
}
/// Result of a single delivery attempt, without request or response content.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SendEventOutput {
    /// Stable Standard Webhooks identifier shared across retries.
    pub webhook_id: String,
    /// HTTP status when the receiver answered.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub status_code: Option<u16>,
}
/// Delivers a JSON event with a stable webhook-id and a fresh signature for each attempt.
pub struct SendEventOperation(pub(crate) Arc<Client>);
impl Mutation for SendEventOperation {
    type Input = SendEventInput;
    type Output = SendEventOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendEvent::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(format!("msg_{}", id.as_str().replace('-', "")))
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let id = call.idempotency_key.as_str();
        let prior = call.attempt().is_some_and(|n| n > 1);
        let failure = |kind, message| Failure::new(kind, "webhook", "sendEvent", message);
        let retry = |kind, message, delay| MutationAttempt::retry(failure(kind, message), delay);
        let output = |status_code| SendEventOutput {
            webhook_id: id.into(),
            status_code,
        };
        let defect = |kind, text| {
            if prior {
                retry(kind, text, 0.0)
            } else {
                MutationAttempt::branch(
                    "defect",
                    output(None),
                    Receipt::default(),
                    Some(failure(kind, text)),
                )
            }
        };
        if self.0.config.delivery_url.is_empty() {
            return defect(FailureKind::Validation, "Missing webhook delivery URL");
        }
        let Some(body) = input
            .payload
            .as_ref()
            .map(|raw| raw.get().as_bytes())
            .filter(|b| b.len() <= self.0.config.max_body_bytes)
        else {
            return defect(
                FailureKind::Validation,
                "Missing or oversized webhook payload",
            );
        };
        let material = match self.0.credentials.resolve(call) {
            Ok(material) if !material.signing_secret.reveal().is_empty() => material,
            Err(e) if !credentials::terminal(&e) => {
                return retry(
                    FailureKind::Availability,
                    "Webhook credentials temporarily unavailable",
                    0.0,
                );
            }
            _ => {
                return defect(
                    FailureKind::Authentication,
                    "Webhook signing secret unavailable",
                );
            }
        };
        let Ok(key) = signing_key(material.signing_secret.reveal()) else {
            return defect(FailureKind::Validation, "Invalid Standard Webhooks key");
        };
        let now = (self.0.clock)();
        let timestamp = match now.duration_since(UNIX_EPOCH) {
            Ok(d) => d.as_secs().to_string(),
            Err(e) => format!(
                "-{}",
                e.duration().as_secs() + u64::from(e.duration().subsec_nanos() != 0)
            ),
        };
        let signature = signature(&key, id, &timestamp, body);
        let request = ProviderHttpRequest::new("POST", &self.0.config.delivery_url)
            .header("Content-Type", "application/json")
            .header("Webhook-Id", id)
            .header("Webhook-Timestamp", timestamp)
            .header(
                "Webhook-Signature",
                format!("v1,{}", STANDARD.encode(signature)),
            )
            .body(body.to_vec());
        let response = match self.0.http.send_traced(&request) {
            Ok(r) => r,
            Err(e) if e.is_provably_not_sent() => {
                return retry(
                    FailureKind::Availability,
                    "Webhook receiver unreachable",
                    0.0,
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Transport,
                    "Webhook receiver did not answer",
                    0.0,
                );
            }
        };
        let status = response.status();
        let observed = (self.0.clock)();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            observed,
        );
        let receipt = || Receipt {
            provider: "webhook".into(),
            provider_object_id: id.into(),
            observed_at: Rfc3339NanoTimestamp::from_system_time_utc(observed),
            ..Default::default()
        };
        let kind = match status {
            200..=299 => {
                return MutationAttempt::branch("delivered", output(Some(status)), receipt(), None);
            }
            408 | 429 => FailureKind::RateLimit,
            409 => FailureKind::Conflict,
            425 | 500.. => FailureKind::Availability,
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422 if !prior => {
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    404 => FailureKind::NotFound,
                    _ => FailureKind::ProviderRejection,
                };
                return MutationAttempt::branch(
                    "rejected",
                    output(Some(status)),
                    receipt(),
                    Some(failure(kind, "Receiver rejected the webhook")),
                );
            }
            _ => FailureKind::Protocol,
        };
        retry(
            kind,
            "Retry webhook delivery with the same webhook ID",
            delay,
        )
    }
}
pub(super) fn signing_key(secret: &str) -> Result<Vec<u8>, ()> {
    if let Some(encoded) = secret.strip_prefix("whsec_") {
        let decoder = base64::engine::GeneralPurpose::new(
            &base64::alphabet::STANDARD,
            base64::engine::general_purpose::PAD.with_decode_allow_trailing_bits(true),
        );
        decoder
            .decode(encoded.replace(['\r', '\n'], ""))
            .ok()
            .filter(|key| !key.is_empty())
            .ok_or(())
    } else {
        Ok(secret.as_bytes().to_vec())
    }
}
pub(super) fn signature(key: &[u8], id: &str, timestamp: &str, body: &[u8]) -> [u8; 32] {
    let mut mac = Hmac::<Sha256>::new_from_slice(key).expect("HMAC accepts arbitrary key lengths");
    for bytes in [id.as_bytes(), b".", timestamp.as_bytes(), b".", body] {
        mac.update(bytes);
    }
    mac.finalize().into_bytes().into()
}
/// Construct an outgoing event Step bound to a webhook connection and its branch targets.
pub fn new_send_event_step<I>(
    config: MutationStepConfig<I, SendEventOperation>,
) -> Result<MutationStep<I, SendEventOperation>, ValidationError> {
    if config.connection.provider != "webhook" {
        return Err(ValidationError::new("Webhook provider differs"));
    }
    MutationStep::new(config)
}
