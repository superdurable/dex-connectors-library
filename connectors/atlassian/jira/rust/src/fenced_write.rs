// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    client::{ReadError, Response, Session, status_kind},
    issue::{FIELD_ID, NUMERIC_ID},
    queries::call_receipt,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, MutationAttempt, Receipt,
    singledispatch::{DecisionKind, Fence, FenceError},
};
use serde::{Deserialize, de::DeserializeOwned};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::time::Duration;

pub(crate) const CALL_PROPERTY: &str = "dex.connector.call";

pub(crate) trait FencedMutation: Sized {
    type Resource: DeserializeOwned;

    const OPERATION: &str;
    const SUBJECT: &str;
    const NOT_FOUND_BRANCH: &str;

    fn write_path(&self) -> String;
    fn provider_id(resource: &Self::Resource) -> &str;
    fn can_complete(resource: &Self::Resource) -> bool;
    fn find(
        &self,
        read_back: &mut ReadBack<'_, '_>,
        provider_id: &str,
    ) -> Result<Option<Self::Resource>, ReadBackRetry>;
    fn complete(self, resource: Self::Resource, receipt: Receipt) -> MutationAttempt<Self>;
    fn rejected_field_ids(&mut self) -> &mut Vec<String>;
}

pub(crate) fn invoke_fenced<Output: FencedMutation>(
    client: &Client,
    call: &Call<'_>,
    timeout: Duration,
    output: Output,
    body: Value,
) -> MutationAttempt<Output> {
    let Ok(fence) = Fence::new(call, timeout, call.max_sends()) else {
        return MutationAttempt::branch(
            "defect",
            output,
            Receipt::default(),
            Some(failure::<Output>(
                FailureKind::LocalDefect,
                "Jira dispatch fence could not be constructed",
            )),
        );
    };
    let decision = fence.decide();
    if decision.kind == DecisionKind::FailClosed {
        return checkpoint_retry::<Output>(0.0);
    }
    let provider_id = decision
        .marker
        .as_ref()
        .map_or("", |marker| marker.provider_id.as_str());
    let has_prior_send = decision.prior_send_upper_bound > 0;
    let needs_read_back =
        has_prior_send || !provider_id.is_empty() || decision.kind != DecisionKind::SendAllowed;
    let session = match client.start_session(call) {
        Ok(session) => session,
        Err(error) => {
            if !needs_read_back && fence.record_not_sent().is_err() {
                return checkpoint_retry::<Output>(match error {
                    ReadError::Retry(_, _, delay) => delay,
                    _ => 0.0,
                });
            }
            return match error {
                ReadError::Retry(kind, message, delay) => {
                    MutationAttempt::retry(failure::<Output>(kind, message), delay)
                }
                ReadError::Branch(_, kind, message) => refusal(
                    has_prior_send,
                    "defect",
                    output,
                    failure::<Output>(kind, message),
                    Receipt::default(),
                ),
            };
        }
    };
    let mut write = FencedWrite {
        read_back: ReadBack {
            client,
            call,
            session,
            marker: format!("{:x}", Sha256::digest(call.id.as_str().as_bytes())),
        },
        receipt: call_receipt(call),
        output,
    };
    if needs_read_back {
        match write.output.find(&mut write.read_back, provider_id) {
            Ok(Some(resource)) => return write.complete(resource),
            Err(ReadBackRetry) => return read_back_retry::<Output>(),
            Ok(None)
                if decision.kind == DecisionKind::ReadBackRequired || !provider_id.is_empty() =>
            {
                return MutationAttempt::uncertain(
                    write.output,
                    failure::<Output>(
                        FailureKind::Availability,
                        format!("Jira {} dispatch may have succeeded", Output::SUBJECT),
                    ),
                    write.receipt,
                );
            }
            Ok(None) => {}
        }
    }
    write.dispatch(&fence, body, decision.prior_send_upper_bound)
}

struct FencedWrite<'a, 'attempt, Output> {
    read_back: ReadBack<'a, 'attempt>,
    receipt: Receipt,
    output: Output,
}

enum Reconciliation {
    Unknown { can_resend: bool },
    Accepted { has_recorded_provider_id: bool },
}

impl<Output: FencedMutation> FencedWrite<'_, '_, Output> {
    fn dispatch(
        mut self,
        fence: &Fence<'_>,
        mut body: Value,
        prior_sends: u32,
    ) -> MutationAttempt<Output> {
        body["properties"] = json!([{"key": CALL_PROPERTY, "value": self.read_back.marker}]);
        let path = self.output.write_path();
        let body = body.to_string();
        let subject = Output::SUBJECT;
        let outcome = fence.dispatch(|deadline| {
            self.read_back.client.exchange_site(
                self.read_back.call,
                &mut self.read_back.session,
                "POST",
                &path,
                Some(body.as_bytes()),
                Some(deadline),
            )
        });
        let has_prior_send = prior_sends > 0;
        let can_resend = prior_sends + 1 < self.read_back.call.max_sends();
        let response = match outcome {
            Ok(Ok(response)) => response,
            Ok(Err(error)) if error.is_provably_not_sent() => {
                return retry_with_checkpoint::<Output>(
                    fence,
                    FailureKind::Transport,
                    format!("Jira could not be reached, so no {subject} was written"),
                    0.0,
                );
            }
            Ok(Err(_)) => {
                return self.reconcile(
                    failure::<Output>(
                        FailureKind::Transport,
                        format!("Jira {subject} outcome is unknown"),
                    ),
                    "",
                    Reconciliation::Unknown { can_resend },
                );
            }
            Err(FenceError::DispatchNotAllowed) => {
                return refusal(
                    has_prior_send,
                    "defect",
                    self.output,
                    failure::<Output>(FailureKind::LocalDefect, "Jira dispatch was not allowed"),
                    self.receipt,
                );
            }
            Err(_) => return checkpoint_retry::<Output>(0.0),
        };
        self.receipt.provider_request_id = response.id;
        match response.status {
            200..=299 => self.accepted(fence, response.body),
            429 => retry_with_checkpoint::<Output>(fence, FailureKind::RateLimit, format!("Jira rate limited the {subject} before writing it"), response.delay),
            503 => retry_with_checkpoint::<Output>(fence, FailureKind::Availability, format!("Jira {subject} is temporarily unavailable"), response.delay),
            status if response.body.is_err() => self.reconcile(
                failure::<Output>(FailureKind::Transport, format!("Jira {subject} outcome is unknown after HTTP {status} with an unreadable body")),
                "",
                Reconciliation::Unknown { can_resend },
            ),
            401 if self.read_back.client.refresh_rejected(self.read_back.call, &mut self.read_back.session) => retry_with_checkpoint::<Output>(
                fence, FailureKind::Authentication, "Jira access token was refreshed for retry", 0.0,
            ),
            status @ (400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) => {
                if status != 404 {
                    self.output.rejected_field_ids().extend(rejected_fields(response.body.ok().flatten()));
                }
                if !has_prior_send && fence.record_can_resend().is_err() {
                    return checkpoint_retry::<Output>(0.0);
                }
                let branch = if status == 404 { Output::NOT_FOUND_BRANCH } else { "providerRejected" };
                let mut message = format!("Jira rejected the {subject} with HTTP {status}");
                if !self.output.rejected_field_ids().is_empty() {
                    message.push_str(&format!(" (fields: {})", self.output.rejected_field_ids().join(", ")));
                }
                refusal(
                    has_prior_send,
                    branch,
                    self.output,
                    failure::<Output>(status_kind(status), message),
                    self.receipt,
                )
            }
            status => self.reconcile(
                failure::<Output>(FailureKind::Availability, format!("Jira {subject} outcome is unknown after HTTP {status}")),
                "",
                Reconciliation::Unknown { can_resend },
            ),
        }
    }

    fn accepted(
        self,
        fence: &Fence<'_>,
        body: Result<Option<Value>, FailureKind>,
    ) -> MutationAttempt<Output> {
        let subject = Output::SUBJECT;
        let reason = match body {
            Ok(document) => {
                if let Some(resource) = decode::<Output::Resource>(document) {
                    let id = Output::provider_id(&resource);
                    if NUMERIC_ID.is_match(id) {
                        let has_recorded_provider_id = fence.record_provider_id(id).is_ok();
                        if Output::can_complete(&resource) {
                            return self.complete(resource);
                        }
                        return self.reconcile(
                            failure::<Output>(
                                FailureKind::Protocol,
                                format!("Jira accepted the {subject} but returned an unusable key"),
                            ),
                            id,
                            Reconciliation::Accepted {
                                has_recorded_provider_id,
                            },
                        );
                    }
                }
                failure::<Output>(
                    FailureKind::Protocol,
                    format!("Jira accepted the {subject} but returned an unusable reference"),
                )
            }
            Err(kind) => failure::<Output>(
                kind,
                format!("Jira accepted the {subject} but returned an unreadable response"),
            ),
        };
        self.reconcile(
            reason,
            "",
            Reconciliation::Accepted {
                has_recorded_provider_id: false,
            },
        )
    }

    fn reconcile(
        mut self,
        reason: Failure,
        provider_id: &str,
        policy: Reconciliation,
    ) -> MutationAttempt<Output> {
        match self.output.find(&mut self.read_back, provider_id) {
            Ok(Some(resource)) => self.complete(resource),
            Err(ReadBackRetry)
                if !matches!(
                    policy,
                    Reconciliation::Accepted {
                        has_recorded_provider_id: false
                    }
                ) =>
            {
                read_back_retry::<Output>()
            }
            Ok(None) if matches!(policy, Reconciliation::Unknown { can_resend: true }) => {
                MutationAttempt::retry(reason, 0.0)
            }
            _ => MutationAttempt::uncertain(self.output, reason, self.receipt),
        }
    }

    fn complete(self, resource: Output::Resource) -> MutationAttempt<Output> {
        self.output.complete(resource, self.receipt)
    }
}

pub(crate) struct ReadBack<'a, 'attempt> {
    client: &'a Client,
    call: &'a Call<'attempt>,
    session: Session,
    marker: String,
}

impl ReadBack<'_, '_> {
    pub(crate) fn matches(&self, value: &str) -> bool {
        value.eq_ignore_ascii_case(&self.marker)
    }

    pub(crate) fn has_property(&mut self, path: &str) -> Result<bool, ReadBackRetry> {
        let property = decode::<Property>(self.read("GET", path, None)?);
        Ok(property.is_some_and(|property| self.matches(&property.value)))
    }

    pub(crate) fn read(
        &mut self,
        method: &'static str,
        path: &str,
        body: Option<&[u8]>,
    ) -> Result<Option<Value>, ReadBackRetry> {
        let response =
            self.client
                .exchange_site(self.call, &mut self.session, method, path, body, None);
        match response {
            Err(_)
            | Ok(Response {
                status: 408 | 429 | 500..,
                ..
            })
            | Ok(Response {
                body: Err(FailureKind::Transport),
                ..
            }) => Err(ReadBackRetry),
            Ok(Response {
                status: 200,
                body: Ok(document),
                ..
            }) => Ok(document),
            _ => Ok(None),
        }
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Property {
    value: String,
}

pub(crate) struct ReadBackRetry;

pub(crate) fn decode<T: DeserializeOwned>(document: Option<Value>) -> Option<T> {
    serde_json::from_value(document?).ok()
}

pub(crate) fn rejected_fields(document: Option<Value>) -> Vec<String> {
    #[derive(Deserialize)]
    struct Rejection {
        errors: Option<std::collections::BTreeMap<String, Option<String>>>,
    }
    decode::<Rejection>(document)
        .and_then(|rejection| rejection.errors)
        .into_iter()
        .flatten()
        .map(|(field, _)| field)
        .filter(|field| FIELD_ID.is_match(field))
        .take(20)
        .collect()
}

fn refusal<Output>(
    has_prior_send: bool,
    branch: &str,
    output: Output,
    reason: Failure,
    receipt: Receipt,
) -> MutationAttempt<Output> {
    if has_prior_send {
        MutationAttempt::uncertain(output, reason, receipt)
    } else {
        MutationAttempt::branch(branch, output, receipt, Some(reason))
    }
}

pub(crate) fn validation_defect<Output: FencedMutation>(
    output: Output,
    message: impl Into<String>,
) -> MutationAttempt<Output> {
    MutationAttempt::branch(
        "defect",
        output,
        Receipt::default(),
        Some(failure::<Output>(FailureKind::Validation, message)),
    )
}

fn failure<Output: FencedMutation>(kind: FailureKind, message: impl Into<String>) -> Failure {
    Failure::new(kind, "jira", Output::OPERATION, message)
}

fn checkpoint_retry<Output: FencedMutation>(delay: f64) -> MutationAttempt<Output> {
    MutationAttempt::retry(
        failure::<Output>(
            FailureKind::Availability,
            "Jira dispatch checkpoint is unavailable",
        ),
        delay,
    )
}

fn read_back_retry<Output: FencedMutation>() -> MutationAttempt<Output> {
    MutationAttempt::retry(
        failure::<Output>(
            FailureKind::Availability,
            format!(
                "Jira {} read-back is temporarily unavailable",
                Output::SUBJECT
            ),
        ),
        0.0,
    )
}

fn retry_with_checkpoint<Output: FencedMutation>(
    fence: &Fence<'_>,
    kind: FailureKind,
    message: impl Into<String>,
    delay: f64,
) -> MutationAttempt<Output> {
    if fence.record_can_resend().is_err() {
        return checkpoint_retry::<Output>(delay);
    }
    MutationAttempt::retry(failure::<Output>(kind, message), delay)
}
