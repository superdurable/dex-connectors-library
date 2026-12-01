// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    delete_message::definite_refusal_status,
    generated_definitions::SchedulePost,
    queries::{numeric_message_id, require_provider, utc_time},
    Client, DispatchError, Exchange,
};
use dex_connectors_sdk::{
    singledispatch::{DecisionKind, Fence},
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::sync::Arc;

const OPERATION: &str = "schedulePost";
type Attempt = MutationAttempt<ScheduledPostReceipt>;

/// Schedule one text message on a Hootsuite social profile.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SchedulePostInput {
    /// Message text. The destination network may enforce a smaller limit than Hootsuite.
    pub text: String,
    /// Decimal ID returned by the social profiles query.
    pub social_profile_id: String,
    /// RFC 3339 UTC send time ending in Z.
    pub scheduled_send_time: String,
}

/// Identity and provider state of a scheduled message.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ScheduledPostReceipt {
    /// Message ID assigned by Hootsuite.
    pub id: String,
    /// Message state returned by Hootsuite.
    pub state: String,
    /// The requested destination profile.
    pub social_profile_id: String,
}

/// Schedule a message using Dex's durable dispatch checkpoint and send cap.
pub struct SchedulePostOperation(pub(crate) Arc<Client>);

impl Mutation for SchedulePostOperation {
    type Input = SchedulePostInput;
    type Output = ScheduledPostReceipt;
    fn definition(&self) -> MutationDefinition {
        SchedulePost::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        if input.text.trim().is_empty()
            || input.text.len() > 10_000
            || !numeric_message_id(&input.social_profile_id)
            || utc_time(&input.scheduled_send_time).is_none()
        {
            return branch(
                "defect",
                FailureKind::Validation,
                "Scheduled message text, profile ID, or UTC time is invalid",
            );
        }
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return branch(
                "defect",
                FailureKind::LocalDefect,
                "Hootsuite dispatch fence is unavailable",
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Availability,
                "Hootsuite dispatch checkpoint is unreadable",
                0.0,
            );
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return uncertain(
                FailureKind::Transport,
                "The send cap is reached and an earlier attempt may have scheduled the message",
            );
        }
        if decision
            .marker
            .as_ref()
            .is_some_and(|marker| !marker.provider_id.is_empty())
        {
            return uncertain(
                FailureKind::Transport,
                "An earlier attempt scheduled the message but confirmation was lost",
            );
        }
        let possible_earlier_send = decision.prior_send_upper_bound > 0;
        let can_resend = decision.prior_send_upper_bound + 1 < call.max_sends();
        let credential = match self.0.resolve_credentials(call) {
            Ok(credential) => credential,
            Err(DispatchError::Credential) if possible_earlier_send => {
                return uncertain(
                    FailureKind::Authentication,
                    "Connection credentials are invalid and an earlier attempt may have scheduled the message",
                );
            }
            Err(DispatchError::Credential) => {
                let _ = fence.record_not_sent(); // A terminal defect cannot cause a resend.
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials are unavailable or require reauthorization",
                );
            }
            Err(DispatchError::Request) => {
                if !possible_earlier_send {
                    let _ = fence.record_not_sent(); // A failed checkpoint leaves the conservative prior marker.
                }
                return retry(
                    FailureKind::Transport,
                    "Hootsuite credential refresh failed",
                    0.0,
                );
            }
        };
        let payload = json!({"text":input.text,"socialProfileIds":[input.social_profile_id],"scheduledSendTime":input.scheduled_send_time});
        let request = self
            .0
            .request("POST", "/v1/messages", &credential)
            .header("Content-Type", "application/json;charset=utf-8")
            .body(payload.to_string().into_bytes());
        let result = fence.dispatch(|deadline| {
            self.0
                .http
                .send_traced_before(&request, deadline)
                .map(|response| self.0.read_exchange(response, credential))
        });
        let exchange = match result {
            Err(_) => {
                return retry(
                    FailureKind::Transport,
                    "Hootsuite dispatch did not start",
                    0.0,
                );
            }
            Ok(Err(error)) if error.is_provably_not_sent() => {
                let _ = fence.record_can_resend(); // Failure leaves the claim counted.
                return retry(
                    FailureKind::Transport,
                    "Hootsuite could not be reached before sending",
                    0.0,
                );
            }
            Ok(Err(_)) => {
                return resend_or_uncertain(
                    can_resend,
                    FailureKind::Transport,
                    "Hootsuite schedule outcome is unknown",
                    0.0,
                );
            }
            Ok(Ok(exchange)) => exchange,
        };
        classify_schedule(exchange, &fence, input, possible_earlier_send, can_resend)
    }
}

/// Build the scheduling Step with a named Hootsuite connection and branch targets.
pub fn new_schedule_post_step<I>(
    config: MutationStepConfig<I, SchedulePostOperation>,
) -> Result<MutationStep<I, SchedulePostOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

fn classify_schedule(
    exchange: Exchange,
    fence: &Fence<'_>,
    input: &SchedulePostInput,
    possible_earlier_send: bool,
    can_resend: bool,
) -> Attempt {
    let status = exchange.status;
    if matches!(status, 429 | 503) {
        if fence.record_can_resend().is_err() {
            return retry(
                FailureKind::Availability,
                "Hootsuite retry checkpoint is unavailable",
                0.0,
            );
        }
        let kind = if status == 429 {
            FailureKind::RateLimit
        } else {
            FailureKind::Availability
        };
        return retry(
            kind,
            "Hootsuite did not schedule the message",
            exchange.delay,
        );
    }
    let success = (200..300).contains(&status);
    let readable = exchange.body.is_ok();
    let decoded = exchange
        .body
        .ok()
        .and_then(|body| decode_schedule_envelope(&body));
    let first = decoded
        .as_ref()
        .and_then(|envelope| envelope.data.as_ref()?.first()?.as_ref())
        .filter(|entry| entry.id.as_ref().is_some_and(|id| !id.is_empty()));
    if success && !readable {
        return uncertain(
            FailureKind::Transport,
            "Hootsuite accepted the request but its response could not be read",
        );
    }
    if let Some(entry) = first {
        if !success {
            return uncertain(
                FailureKind::Protocol,
                "Hootsuite returned a contradictory schedule response",
            );
        }
        let id = entry.id.as_deref().expect("message ID was checked");
        if exchange
            .credentials
            .contains_secret(&Value::String(id.into()))
        {
            return uncertain(
                FailureKind::Protocol,
                "Hootsuite returned credential material instead of an acknowledgment",
            );
        }
        let _ = fence.record_provider_id(id); // A failed checkpoint leaves the existing claim.
        let state = entry.state.as_deref().unwrap_or_default();
        let profile = entry
            .social_profile
            .as_ref()
            .and_then(|profile| profile.id.as_deref())
            .unwrap_or_default();
        let valid_profile = profile.is_empty() || profile == input.social_profile_id;
        let single = decoded
            .as_ref()
            .and_then(|envelope| envelope.data.as_ref())
            .is_some_and(|entries| entries.len() == 1);
        if status != 200
            || !single
            || !valid_profile
            || state.is_empty()
            || exchange
                .credentials
                .contains_secret(&Value::String(state.into()))
        {
            return uncertain(
                FailureKind::Protocol,
                "Hootsuite accepted the request but returned an unexpected schedule response",
            );
        }
        return MutationAttempt::branch(
            "scheduled",
            ScheduledPostReceipt {
                id: id.into(),
                state: state.into(),
                social_profile_id: input.social_profile_id.clone(),
            },
            Receipt::default(),
            None,
        );
    }
    if success {
        return uncertain(
            FailureKind::Protocol,
            "Hootsuite accepted the request but its response is malformed",
        );
    }
    if readable && definite_refusal_status(status) {
        let kind = match status {
            401 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            _ => FailureKind::ProviderRejection,
        };
        let reason = format!("Hootsuite rejected HTTP {status}");
        if possible_earlier_send {
            return uncertain(kind, &reason);
        }
        let _ = fence.record_can_resend(); // A terminal refusal cannot cause a resend.
        return branch("providerRejected", kind, &reason);
    }
    resend_or_uncertain(
        can_resend,
        FailureKind::Availability,
        &format!("Hootsuite schedule outcome is unknown after HTTP {status}"),
        exchange.delay,
    )
}

fn decode_schedule_envelope(body: &[u8]) -> Option<ScheduleEnvelope> {
    let value: Value = serde_json::from_slice(body).ok()?;
    let envelope = value.as_object()?;
    if let Some(data) = envelope.get("data").filter(|data| !data.is_null()) {
        for entry in data.as_array()?.iter().filter(|entry| !entry.is_null()) {
            let fields = entry.as_object()?;
            if let Some(profile) = fields
                .get("socialProfile")
                .filter(|profile| !profile.is_null())
            {
                profile.as_object()?;
            }
        }
    }
    serde_json::from_value(value).ok()
}

#[derive(Deserialize)]
struct ScheduleEnvelope {
    data: Option<Vec<Option<ScheduledEntry>>>,
}
#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct ScheduledEntry {
    id: Option<String>,
    state: Option<String>,
    social_profile: Option<ScheduledProfile>,
}
#[derive(Deserialize)]
struct ScheduledProfile {
    id: Option<String>,
}

fn resend_or_uncertain(can_resend: bool, kind: FailureKind, message: &str, delay: f64) -> Attempt {
    if can_resend {
        retry(kind, message, delay)
    } else {
        uncertain(kind, message)
    }
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> Attempt {
    MutationAttempt::retry(Failure::new(kind, "hootsuite", OPERATION, message), delay)
}
fn uncertain(kind: FailureKind, message: &str) -> Attempt {
    MutationAttempt::uncertain(
        ScheduledPostReceipt::default(),
        Failure::new(kind, "hootsuite", OPERATION, message),
        Receipt::default(),
    )
}
fn branch(route: &str, kind: FailureKind, message: &str) -> Attempt {
    MutationAttempt::branch(
        route,
        ScheduledPostReceipt::default(),
        Receipt::default(),
        Some(Failure::new(kind, "hootsuite", OPERATION, message)),
    )
}

#[cfg(test)]
mod tests {
    use super::decode_schedule_envelope;

    #[test]
    fn schedule_envelope_accepts_null_entries_but_requires_objects() {
        for malformed in [
            br#"[[{"id":"message"}]]"#.as_slice(),
            br#"{"data":[["message","SCHEDULED"]]}"#,
            br#"{"data":[{"id":"message","socialProfile":["profile"]}]}"#,
        ] {
            assert!(decode_schedule_envelope(malformed).is_none());
        }
        let response =
            decode_schedule_envelope(br#"{"data":[{"id":"message","socialProfile":null},null]}"#)
                .expect("valid envelope");
        let entries = response.data.expect("entries are present");
        assert_eq!(entries.len(), 2);
        assert!(entries[1].is_none());
    }
}
