// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, credentials, generated_definitions,
    reply::{self, Reply},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    providerhttp::ProviderHttpRequest,
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};

use std::sync::Arc;

use crate::{SendApplicationMessageInput, access_token::TokenError, fields::Fields};
use std::time::Duration;

/// Accepted message ID and the recipients that WeCom skipped.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SentApplicationMessage {
    /// Provider message ID when supplied.
    pub message_id: String,
    /// Unavailable or unknown user accounts.
    pub invalid_user_ids: Vec<String>,
    /// Unavailable or unknown departments.
    pub invalid_department_ids: Vec<String>,
    /// Unavailable or unknown tags.
    pub invalid_tag_ids: Vec<String>,
    /// Visible users lacking an interface license.
    pub unlicensed_user_ids: Vec<String>,
}
impl SentApplicationMessage {
    fn decode(bytes: &[u8]) -> Option<Self> {
        let fields: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
        let mut result = Self::default();
        for (key, raw) in fields.0 {
            if raw.get() == "null" {
                continue;
            }
            let list = match key.to_ascii_lowercase().as_str() {
                "msgid" => {
                    result.message_id = serde_json::from_str(raw.get()).ok()?;
                    continue;
                }
                "invaliduser" => &mut result.invalid_user_ids,
                "invalidparty" => &mut result.invalid_department_ids,
                "invalidtag" => &mut result.invalid_tag_ids,
                "unlicenseduser" => &mut result.unlicensed_user_ids,
                _ => continue,
            };
            let ids: String = serde_json::from_str(raw.get()).ok()?;
            *list = ids
                .split('|')
                .filter(|id| !id.is_empty())
                .map(str::to_owned)
                .collect();
        }
        Some(result)
    }
}
/// Bounded self-built application post that restores confirmed delivery from the Step checkpoint.
pub struct SendApplicationMessageOperation(pub(crate) Arc<Client>);
type Attempt = MutationAttempt<SentApplicationMessage>;
fn failure(kind: FailureKind, text: &str) -> Failure {
    Failure::new(kind, "wecom", "sendApplicationMessage", text)
}
fn retry(kind: FailureKind, text: &str, delay: f64) -> Attempt {
    Attempt::retry(failure(kind, text), delay)
}
fn uncertain(kind: FailureKind, text: &str) -> Attempt {
    Attempt::uncertain(
        SentApplicationMessage::default(),
        failure(kind, text),
        Receipt::default(),
    )
}
fn failed(branch: &str, kind: FailureKind, text: &str) -> Attempt {
    Attempt::branch(
        branch,
        SentApplicationMessage::default(),
        Receipt::default(),
        Some(failure(kind, text)),
    )
}
fn accepted(result: SentApplicationMessage) -> Attempt {
    Attempt::branch("sent", result, Receipt::default(), None)
}
impl Mutation for SendApplicationMessageOperation {
    type Input = SendApplicationMessageInput;
    type Output = SentApplicationMessage;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendApplicationMessage::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        if input.validate().is_err() {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid WeCom application message",
            );
        }
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return failed(
                "defect",
                FailureKind::LocalDefect,
                "WeCom dispatch fence unavailable",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Availability,
                "WeCom dispatch checkpoint unreadable",
                0.0,
            );
        }
        if let Some(marker) = decision.marker.filter(|m| !m.provider_id.is_empty()) {
            let mut result = SentApplicationMessage::default();
            if marker.provider_id != "errcode-0" {
                result.message_id = marker.provider_id;
            }
            return accepted(result);
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return uncertain(FailureKind::Transport, "WeCom post may already exist");
        }
        let prior = decision.prior_send_upper_bound;
        if prior > 0
            && call
                .first_attempt_at()
                .and_then(|start| start.elapsed().ok())
                .is_some_and(|age| age >= Duration::from_secs(230 * 60))
        {
            return uncertain(
                FailureKind::Transport,
                "The earlier send exceeds the WeCom duplicate-check resend window",
            );
        }
        let local = |branch, kind| {
            if prior > 0 {
                return uncertain(kind, "Earlier post may have been delivered");
            }
            // A failed checkpoint preserves the previous marker.
            let _ = fence.record_not_sent();
            failed(
                branch,
                kind,
                "WeCom application credentials unavailable or refused",
            )
        };
        let before_sending = |kind| {
            if prior == 0 {
                // Preserve an earlier possible send across token exchange failures.
                let _ = fence.record_not_sent();
            }
            retry(
                kind,
                "WeCom credentials or access token temporarily unavailable",
                0.0,
            )
        };
        let (corp, agent, secret) = match self.0.credentials.resolve(call) {
            Ok(Credentials::Application {
                corp_id,
                agent_id,
                corp_secret,
            }) => (corp_id, agent_id, corp_secret),
            Ok(Credentials::GroupRobot { webhook_key }) => {
                return local(
                    "defect",
                    if webhook_key.reveal().is_empty() {
                        FailureKind::Authentication
                    } else {
                        FailureKind::Validation
                    },
                );
            }
            Err(e) if credentials::terminal(&e) => {
                return local("defect", FailureKind::Authentication);
            }
            Err(_) => return before_sending(FailureKind::Authentication),
        };
        if !(4..=64).contains(&corp.len())
            || !corp.bytes().all(|b| b.is_ascii_alphanumeric())
            || !(1..=10).contains(&agent.len())
            || agent.starts_with('0')
            || !agent.bytes().all(|b| b.is_ascii_digit())
            || !dex_connectors_sdk::providerhttp::is_header_safe_credential(secret.reveal())
        {
            return local("defect", FailureKind::Authentication);
        }
        let Ok(body) = input.request_body(agent.parse().expect("validated decimal agent ID"))
        else {
            return local("defect", FailureKind::LocalDefect);
        };
        let token = match self.0.access_token(&corp, &secret) {
            Ok(token) => token,
            Err(TokenError::Rejected(kind)) => return local("providerRejected", kind),
            Err(TokenError::Retry(kind)) => return before_sending(kind),
        };
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("access_token", token.value.reveal())
            .finish();
        let request = ProviderHttpRequest::new(
            "POST",
            format!("{}/cgi-bin/message/send?{query}", self.0.endpoint),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body(body);
        let unknown = |kind, delay| {
            if prior + 1 < call.max_sends() {
                retry(kind, "WeCom post outcome unknown", delay)
            } else {
                uncertain(kind, "WeCom post outcome unknown")
            }
        };
        let can_resend = || {
            let _ = fence.record_can_resend();
        }; // A failed checkpoint still counts this send.
        let refused = |kind, text: &str| {
            if prior > 0 {
                return uncertain(kind, text);
            }
            can_resend();
            failed("providerRejected", kind, text)
        };
        let reply = match fence.dispatch(|deadline| {
            self.0
                .http
                .send_traced_before(&request, deadline)
                .map(|response| Reply::read(response, self.0.max_response_bytes))
        }) {
            Err(_) => return retry(FailureKind::Transport, "WeCom post did not start", 0.0),
            Ok(Err(error)) if error.is_provably_not_sent() => {
                can_resend();
                return retry(
                    FailureKind::Transport,
                    "WeCom unreachable before sending",
                    0.0,
                );
            }
            Ok(Err(_)) => return unknown(FailureKind::Transport, 0.0),
            Ok(Ok(response)) => response,
        };
        match reply.status {
            429 | 503 => {
                can_resend();
                return retry(
                    if reply.status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    "WeCom temporarily refused the post",
                    0.0,
                );
            }
            status if reply::definite_refusal(status) => {
                return if reply.readable_refusal() {
                    refused(
                        FailureKind::ProviderRejection,
                        &format!("WeCom rejected HTTP {status}"),
                    )
                } else {
                    unknown(FailureKind::Protocol, 0.0)
                };
            }
            200..=299 => {}
            _ => return unknown(FailureKind::Availability, 0.0),
        }
        let code = match &reply.body {
            Err(FailureKind::Transport) => {
                return uncertain(
                    FailureKind::Transport,
                    "WeCom success response was interrupted",
                );
            }
            Err(kind) => return unknown(*kind, 0.0),
            Ok(bytes) => match reply::errcode(bytes) {
                Some(code) => code,
                None => return unknown(FailureKind::Protocol, 0.0),
            },
        };
        let kind = reply::provider_failure(code);
        if matches!(code, 40014 | 41001 | 42001) {
            token.invalidate();
            can_resend();
            return retry(kind, "WeCom refused the cached access token", 0.0);
        }
        if matches!(code, -1 | 45009 | 45033) {
            can_resend();
            return retry(kind, "WeCom deferred the post", 0.0);
        }
        if code != 0 {
            let mut reason = format!("WeCom rejected the post with errcode {code}");
            if code == 60020 {
                reason.push_str("; add the Dex Worker's public egress IP to the application's 企业可信IP (Trusted Company IP)");
            }
            return refused(kind, &reason);
        }
        // A lost acceptance checkpoint leaves the claim.
        let Some(result) = SentApplicationMessage::decode(reply.body.as_ref().unwrap()) else {
            return uncertain(
                FailureKind::Protocol,
                "WeCom accepted the application message but returned malformed recipient details",
            );
        };
        let id = &result.message_id;
        let marker = if (1..=128).contains(&id.len())
            && id
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || b"_=+/-".contains(&b))
        {
            id
        } else {
            "errcode-0"
        };
        let _ = fence.record_provider_id(marker);
        accepted(result)
    }
}
/// Construct an application message Mutation Step with its named connection and branch targets.
pub fn new_send_application_message_step<I>(
    config: MutationStepConfig<I, SendApplicationMessageOperation>,
) -> Result<MutationStep<I, SendApplicationMessageOperation>, ValidationError> {
    if config.connection.provider != "wecom" {
        return Err(ValidationError::new("WeCom provider differs"));
    }
    MutationStep::new(config)
}
