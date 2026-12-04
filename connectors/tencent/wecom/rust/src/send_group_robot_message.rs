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
use serde_json::json;
use std::sync::Arc;

/// One text or markdown message for the group that owns the configured robot.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendGroupRobotMessageInput {
    /// WeCom message format, either text or markdown.
    pub message_type: String,
    /// Nonempty UTF-8 content. Text allows 2048 bytes and markdown 4096.
    pub content: String,
    /// Member IDs to mention in a text message. The value @all mentions everyone.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub mentioned_user_ids: Vec<String>,
    /// Mobile numbers to mention in a text message.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub mentioned_mobile_numbers: Vec<String>,
}
impl SendGroupRobotMessageInput {
    fn valid(&self) -> bool {
        if self.content.is_empty() {
            return false;
        }
        match self.message_type.as_str() {
            "text" => {
                self.content.len() <= 2048
                    && self
                        .mentioned_user_ids
                        .iter()
                        .chain(&self.mentioned_mobile_numbers)
                        .all(|s| {
                            (1..=64).contains(&s.len())
                                && s.bytes().all(|b| b.is_ascii_graphic() && b != b'|')
                        })
            }
            "markdown" => {
                self.content.len() <= 4096
                    && self.mentioned_user_ids.is_empty()
                    && self.mentioned_mobile_numbers.is_empty()
            }
            _ => false,
        }
    }
    fn request_body(&self) -> Vec<u8> {
        let mut message = json!({"content":self.content});
        if !self.mentioned_user_ids.is_empty() {
            message["mentioned_list"] = json!(self.mentioned_user_ids);
        }
        if !self.mentioned_mobile_numbers.is_empty() {
            message["mentioned_mobile_list"] = json!(self.mentioned_mobile_numbers);
        }
        json!({"msgtype":self.message_type,(&self.message_type):message})
            .to_string()
            .into_bytes()
    }
}
/// Confirms a group robot post without repeating its content.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SentGroupRobotMessage {
    /// Accepted message format.
    pub message_type: String,
    /// UTF-8 byte length of the accepted message.
    pub content_bytes: usize,
}
/// Bounded group robot post that restores confirmed delivery from the Step checkpoint.
pub struct SendGroupRobotMessageOperation(pub(crate) Arc<Client>);
type Attempt = MutationAttempt<SentGroupRobotMessage>;
fn failure(kind: FailureKind, text: &str) -> Failure {
    Failure::new(kind, "wecom", "sendGroupRobotMessage", text)
}
fn retry(kind: FailureKind, text: &str, delay: f64) -> Attempt {
    Attempt::retry(failure(kind, text), delay)
}
fn uncertain(kind: FailureKind, text: &str) -> Attempt {
    Attempt::uncertain(
        SentGroupRobotMessage::default(),
        failure(kind, text),
        Receipt::default(),
    )
}
fn failed(branch: &str, kind: FailureKind, text: &str) -> Attempt {
    Attempt::branch(
        branch,
        SentGroupRobotMessage::default(),
        Receipt::default(),
        Some(failure(kind, text)),
    )
}
fn accepted(input: &SendGroupRobotMessageInput) -> Attempt {
    Attempt::branch(
        "sent",
        SentGroupRobotMessage {
            message_type: input.message_type.clone(),
            content_bytes: input.content.len(),
        },
        Receipt::default(),
        None,
    )
}
impl Mutation for SendGroupRobotMessageOperation {
    type Input = SendGroupRobotMessageInput;
    type Output = SentGroupRobotMessage;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendGroupRobotMessage::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        if !input.valid() {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid WeCom group robot message",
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
        if decision
            .marker
            .is_some_and(|m| m.provider_id == "errcode-0")
        {
            return accepted(input);
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return uncertain(FailureKind::Transport, "WeCom post may already exist");
        }
        let prior = decision.prior_send_upper_bound;
        let local = |kind| {
            if prior > 0 {
                return uncertain(kind, "Earlier post may have been delivered");
            }
            // A failed checkpoint preserves the previous marker.
            let _ = fence.record_not_sent();
            failed("defect", kind, "Invalid WeCom group robot connection")
        };
        let key = match self.0.credentials.resolve(call) {
            Ok(Credentials::GroupRobot { webhook_key }) => webhook_key,
            Ok(Credentials::Application {
                corp_id,
                agent_id,
                corp_secret,
            }) => {
                return local(
                    if corp_id.is_empty() || agent_id.is_empty() || corp_secret.reveal().is_empty()
                    {
                        FailureKind::Authentication
                    } else {
                        FailureKind::Validation
                    },
                );
            }
            Err(e) if credentials::terminal(&e) => return local(FailureKind::Authentication),
            Err(_) => {
                if prior == 0 {
                    let _ = fence.record_not_sent();
                } // Preserve any earlier possible send.
                return retry(
                    FailureKind::Authentication,
                    "WeCom credentials temporarily unavailable",
                    0.0,
                );
            }
        };
        if !(8..=64).contains(&key.reveal().len())
            || !key
                .reveal()
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || b == b'-')
        {
            return local(FailureKind::Authentication);
        }
        let request = ProviderHttpRequest::new(
            "POST",
            format!(
                "{}/cgi-bin/webhook/send?key={}",
                self.0.endpoint,
                key.reveal()
            ),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body(input.request_body());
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
                    reply.delay,
                );
            }
            status if reply::definite_refusal(status) => {
                return if reply.readable_refusal() {
                    refused(
                        FailureKind::ProviderRejection,
                        &format!("WeCom rejected HTTP {status}"),
                    )
                } else {
                    unknown(FailureKind::Protocol, reply.delay)
                };
            }
            200..=299 => {}
            _ => return unknown(FailureKind::Availability, reply.delay),
        }
        let code = match reply.body {
            Err(FailureKind::Transport) => {
                return uncertain(
                    FailureKind::Transport,
                    "WeCom success response was interrupted",
                );
            }
            Err(kind) => return unknown(kind, 0.0),
            Ok(bytes) => match reply::errcode(&bytes) {
                Some(code) => code,
                None => return unknown(FailureKind::Protocol, 0.0),
            },
        };
        let kind = reply::provider_failure(code);
        if matches!(code, -1 | 45009 | 45033) {
            can_resend();
            return retry(
                kind,
                "WeCom deferred the post",
                if code == 45009 { 60.0 } else { 0.0 },
            );
        }
        if code != 0 {
            let mut reason = format!("WeCom rejected the post with errcode {code}");
            if code == 60020 {
                reason.push_str("; add the Dex Worker's public egress IP to the application's 企业可信IP (Trusted Company IP)");
            }
            return refused(kind, &reason);
        }
        // A lost acceptance checkpoint leaves the claim.
        let _ = fence.record_provider_id("errcode-0");
        accepted(input)
    }
}
/// Construct a group robot Mutation Step with its named connection and branch targets.
pub fn new_send_group_robot_message_step<I>(
    config: MutationStepConfig<I, SendGroupRobotMessageOperation>,
) -> Result<MutationStep<I, SendGroupRobotMessageOperation>, ValidationError> {
    if config.connection.provider != "wecom" {
        return Err(ValidationError::new("WeCom provider differs"));
    }
    MutationStep::new(config)
}
