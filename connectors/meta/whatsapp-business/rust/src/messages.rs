// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, credentials,
    fields::Fields,
    generated_definitions,
    phone_numbers::{graph_retry, numeric_id},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    providerhttp::{self, ProviderHttpRequest},
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// Plain text for a WhatsApp customer service conversation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendTextMessageInput {
    /// Numeric sender ID from the business account's phone-number listing.
    pub phone_number_id: String,
    /// International recipient number without the leading plus sign.
    pub recipient: String,
    /// Nonempty UTF-8 message of at most 4096 bytes.
    pub text: String,
}
/// An approved WhatsApp template, its locale and optional body substitutions.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendTemplateMessageInput {
    /// Numeric ID of the registered sender.
    pub phone_number_id: String,
    /// International recipient number without the leading plus sign.
    pub recipient: String,
    /// Lowercase alphanumeric template name, optionally containing underscores.
    pub template_name: String,
    /// Approved language code such as en_US.
    pub language_code: String,
    /// Up to 50 nonempty UTF-8 substitutions in body placeholder order.
    #[serde(skip_serializing_if = "Vec::is_empty", deserialize_with = "parameters")]
    pub body_parameters: Vec<String>,
}
fn parameters<'de, D: serde::Deserializer<'de>>(source: D) -> Result<Vec<String>, D::Error> {
    Ok(Option::<Vec<String>>::deserialize(source)?.unwrap_or_default())
}
/// Message identifier confirming Meta accepted the request.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SentMessage {
    /// Provider-assigned wamid. Acceptance precedes delivery.
    pub message_id: String,
}
fn address(sender: &str, recipient: &str) -> bool {
    numeric_id(sender)
        && (6..=15).contains(&recipient.len())
        && !recipient.starts_with('0')
        && recipient.bytes().all(|b| b.is_ascii_digit())
}
impl SendTextMessageInput {
    fn payload(&self) -> Option<Value> {
        (address(&self.phone_number_id,&self.recipient) && (1..=4096).contains(&self.text.len())).then(||json!({"messaging_product":"whatsapp","recipient_type":"individual","to":self.recipient,"type":"text","text":{"preview_url":false,"body":self.text}}))
    }
}
impl SendTemplateMessageInput {
    fn payload(&self) -> Option<Value> {
        let (language, region) = self
            .language_code
            .split_once('_')
            .map_or((self.language_code.as_str(), None), |(a, b)| (a, Some(b)));
        if !address(&self.phone_number_id, &self.recipient)
            || !(1..=512).contains(&self.template_name.len())
            || !self
                .template_name
                .bytes()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'_')
            || !(2..=3).contains(&language.len())
            || !language.bytes().all(|b| b.is_ascii_lowercase())
            || region.is_some_and(|s| s.len() != 2 || !s.bytes().all(|b| b.is_ascii_uppercase()))
            || self.body_parameters.len() > 50
            || self
                .body_parameters
                .iter()
                .any(|s| !(1..=1024).contains(&s.len()))
        {
            return None;
        }
        let mut template =
            json!({"name":self.template_name,"language":{"code":self.language_code}});
        if !self.body_parameters.is_empty() {
            let parameters: Vec<_> = self
                .body_parameters
                .iter()
                .map(|s| json!({"type":"text","text":s}))
                .collect();
            template["components"] = json!([{"type":"body","parameters":parameters}]);
        }
        Some(
            json!({"messaging_product":"whatsapp","recipient_type":"individual","to":self.recipient,"type":"template","template":template}),
        )
    }
}

/// Send a WhatsApp text message using the Step's bounded dispatch fence.
pub struct SendTextMessageOperation(pub(crate) Arc<Client>);
impl Mutation for SendTextMessageOperation {
    type Input = SendTextMessageInput;
    type Output = SentMessage;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendTextMessage::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<SentMessage> {
        self.0.send_message(
            call,
            "sendTextMessage",
            &input.phone_number_id,
            input.payload(),
            self.definition().step_defaults.execute_method_timeout,
        )
    }
}
/// Construct a text message Step with the application's named connection and branches.
pub fn new_send_text_message_step<I>(
    config: MutationStepConfig<I, SendTextMessageOperation>,
) -> Result<MutationStep<I, SendTextMessageOperation>, ValidationError> {
    if config.connection.provider != "whatsapp-business" {
        return Err(ValidationError::new("WhatsApp Business provider differs"));
    }
    MutationStep::new(config)
}

/// Send a WhatsApp template message using the Step's bounded dispatch fence.
pub struct SendTemplateMessageOperation(pub(crate) Arc<Client>);
impl Mutation for SendTemplateMessageOperation {
    type Input = SendTemplateMessageInput;
    type Output = SentMessage;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendTemplateMessage::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<SentMessage> {
        self.0.send_message(
            call,
            "sendTemplateMessage",
            &input.phone_number_id,
            input.payload(),
            self.definition().step_defaults.execute_method_timeout,
        )
    }
}
/// Construct a template message Step with the application's named connection and branches.
pub fn new_send_template_message_step<I>(
    config: MutationStepConfig<I, SendTemplateMessageOperation>,
) -> Result<MutationStep<I, SendTemplateMessageOperation>, ValidationError> {
    if config.connection.provider != "whatsapp-business" {
        return Err(ValidationError::new("WhatsApp Business provider differs"));
    }
    MutationStep::new(config)
}
impl Client {
    fn send_message(
        &self,
        call: &Call<'_>,
        operation: &str,
        sender: &str,
        payload: Option<Value>,
        timeout: Duration,
    ) -> MutationAttempt<SentMessage> {
        let failure = |kind, text: &str| Failure::new(kind, "whatsapp-business", operation, text);
        let failed = |branch, kind, text| {
            MutationAttempt::branch(
                branch,
                SentMessage::default(),
                Receipt::default(),
                Some(failure(kind, text)),
            )
        };
        let uncertain = |kind, text| {
            MutationAttempt::uncertain(
                SentMessage::default(),
                failure(kind, text),
                Receipt::default(),
            )
        };
        let retry = |kind, text, delay| MutationAttempt::retry(failure(kind, text), delay);
        let Some(body) = payload
            .map(|v| {
                v.to_string()
                    .replace('&', r"\u0026")
                    .replace('<', r"\u003c")
                    .replace('>', r"\u003e")
                    .replace('\u{2028}', r"\u2028")
                    .replace('\u{2029}', r"\u2029")
            })
            .filter(|b| b.len() <= 65536)
        else {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid WhatsApp message",
            );
        };
        let Ok(fence) = Fence::new(call, timeout, call.max_sends()) else {
            return failed(
                "defect",
                FailureKind::LocalDefect,
                "Meta dispatch fence unavailable",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Availability,
                "Meta dispatch checkpoint unreadable",
                0.0,
            );
        }
        if matches!(
            decision.kind,
            DecisionKind::ReadBackRequired | DecisionKind::ReadBackThenResendAllowed
        ) {
            if let Some(marker) = decision.marker.filter(|m| valid_id(&m.provider_id)) {
                return accepted(marker.provider_id);
            }
            if decision.kind == DecisionKind::ReadBackRequired {
                return uncertain(FailureKind::Transport, "Earlier message may have been sent");
            }
        }
        let prior = decision.prior_send_upper_bound;
        let token = match self.credentials.resolve(call) {
            Ok(c) if providerhttp::is_header_safe_credential(c.access_token.reveal()) => {
                c.access_token
            }
            result => {
                if prior == 0 {
                    let _ = fence.record_not_sent();
                } // An unwritten checkpoint preserves the previous claim.
                if result.is_err_and(|e| !credentials::terminal(&e)) {
                    return retry(
                        if prior == 0 {
                            FailureKind::Availability
                        } else {
                            FailureKind::Authentication
                        },
                        "Meta credentials temporarily unavailable",
                        0.0,
                    );
                }
                if prior > 0 {
                    return uncertain(
                        FailureKind::Authentication,
                        "Earlier message may have been sent",
                    );
                }
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Meta credentials",
                );
            }
        };
        let request =
            ProviderHttpRequest::new("POST", format!("{}/{sender}/messages", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()))
                .header("Content-Type", "application/json")
                .body(body.into_bytes());
        let unknown = |kind, delay| {
            if prior + 1 < call.max_sends() {
                retry(kind, "Meta message outcome unknown", delay)
            } else {
                uncertain(kind, "Meta send cap reached after an unknown outcome")
            }
        };
        let (status, delay, body) = match fence.dispatch(|deadline| {
            self.http
                .send_traced_before(&request, deadline)
                .map(|mut response| {
                    let delay = providerhttp::parse_retry_after(
                        response.headers().get("Retry-After").unwrap_or(""),
                        SystemTime::now(),
                    );
                    (
                        response.status(),
                        delay,
                        providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
                            .ok(),
                    )
                })
        }) {
            Err(_) => return retry(FailureKind::Transport, "Meta dispatch did not start", 0.0),
            Ok(Err(e)) if e.is_provably_not_sent() => {
                let _ = fence.record_can_resend();
                return retry(
                    FailureKind::Transport,
                    "Meta unreachable before sending",
                    0.0,
                );
            }
            Ok(Err(_)) => return unknown(FailureKind::Transport, 0.0),
            Ok(Ok(reply)) => reply,
        };
        let graph_error = if (400..500).contains(&status) {
            body.as_deref().and_then(graph_retry)
        } else {
            None
        };
        let limited = status == 429 || graph_error == Some(FailureKind::RateLimit);
        if limited || status == 503 {
            if fence.record_can_resend().is_err() {
                return retry(
                    FailureKind::Availability,
                    "Meta retry checkpoint unavailable",
                    0.0,
                );
            }
            return retry(
                if limited {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Meta did not process the send",
                delay,
            );
        }
        let confirmation = body.as_deref().and_then(message_confirmation);
        if (200..300).contains(&status) {
            if body.is_none() {
                return uncertain(FailureKind::Transport, "Meta acceptance body unreadable");
            }
            if let Some((id, true)) = confirmation
                && !id.contains(token.reveal())
            {
                // A lost acceptance checkpoint preserves the send claim.
                let _ = fence.record_provider_id(&id);
                return accepted(id);
            }
            return uncertain(
                FailureKind::Protocol,
                "Meta acceptance confirmation incomplete",
            );
        }
        if confirmation.is_some() {
            return uncertain(
                FailureKind::Protocol,
                "Contradictory Meta send confirmation",
            );
        }
        if graph_error.is_none()
            && body.is_some()
            && matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
        {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            if prior > 0 {
                return uncertain(kind, "Earlier message may have been sent");
            }
            let _ = fence.record_can_resend(); // Terminal refusal needs no further dispatch.
            return failed("providerRejected", kind, "Meta refused the message");
        }
        unknown(FailureKind::Availability, delay)
    }
}
fn valid_id(id: &str) -> bool {
    id.starts_with("wamid.") && id.len() > 6
}
fn accepted(message_id: String) -> MutationAttempt<SentMessage> {
    MutationAttempt::branch("sent", SentMessage { message_id }, Receipt::default(), None)
}
fn message_confirmation(body: &[u8]) -> Option<(String, bool)> {
    let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let (mut product, mut id, mut count) = (String::new(), String::new(), 0);
    for (key, raw) in fields.0 {
        if key.eq_ignore_ascii_case("messaging_product") && raw.get() != "null" {
            product = serde_json::from_str(raw.get()).ok()?;
        }
        if key.eq_ignore_ascii_case("messages") {
            let rows: Option<Vec<Option<Fields>>> = serde_json::from_str(raw.get()).ok()?;
            let rows = rows.unwrap_or_default();
            count = rows.len();
            id.clear();
            for (index, row) in rows.into_iter().enumerate() {
                for (name, value) in row.into_iter().flat_map(|fields| fields.0) {
                    if name.eq_ignore_ascii_case("id") && value.get() != "null" {
                        let parsed: String = serde_json::from_str(value.get()).ok()?;
                        if index == 0 {
                            id = parsed;
                        }
                    }
                }
            }
        }
    }
    valid_id(&id).then_some((id, count == 1 && product == "whatsapp"))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn validates_utf8_bytes_and_approved_template_address() {
        let mut text = SendTextMessageInput {
            phone_number_id: "001".into(),
            recipient: "123456".into(),
            text: "é".repeat(2048),
        };
        assert!(text.payload().is_some());
        text.text.push('x');
        assert!(text.payload().is_none());
        let mut template = SendTemplateMessageInput {
            phone_number_id: "001".into(),
            recipient: "123456".into(),
            template_name: "order_1".into(),
            language_code: "en_US".into(),
            body_parameters: vec!["é".repeat(512); 50],
        };
        assert!(template.payload().is_some());
        template.body_parameters[0].push('x');
        assert!(template.payload().is_none());
        template.body_parameters.clear();
        for lang in ["en_us", "EN", "abc_DEF", "a", "en_US_EU"] {
            template.language_code = lang.into();
            assert!(template.payload().is_none());
        }
        template.language_code = "zh".into();
        template.recipient = "+123456".into();
        assert!(template.payload().is_none());
    }
}
