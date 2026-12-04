// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    client::{ReadError, Session, WriteOutcome, status_kind},
    generated_definitions::AddComment,
    search::valid_id,
    written_body,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp,
    ValidationError,
    singledispatch::{DecisionKind, Fence, FenceError},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{sync::Arc, time::SystemTime};

const OPERATION: &str = "addComment";

/// Request a footer comment on one Confluence page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentInput {
    /// Numeric Confluence page ID.
    pub page_id: String,
    /// Comment text, up to 262,144 characters.
    pub body: String,
    /// Input format, either markdown or plainText. Blank reads Markdown.
    pub body_format: String,
}

/// Footer comment result. Non-success branches echo the requested page ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct AddCommentOutput {
    /// Requested page ID.
    pub page_id: String,
    /// Numeric comment ID on the added branch.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub comment_id: String,
    /// Creation timestamp, or zero when unavailable.
    pub created_at: Rfc3339NanoTimestamp,
    /// Whether reading the page's comments confirmed the write.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_confirmed_by_read_back: bool,
}

/// Adds a footer comment and checks for an earlier send before resending.
pub struct AddCommentOperation(Arc<Client>);

impl Client {
    /// Bind the addComment Mutation.
    pub fn add_comment(self: &Arc<Self>) -> AddCommentOperation {
        AddCommentOperation(self.clone())
    }
}

/// Bind addComment to a Dex Step and an Atlassian connection.
pub fn new_add_comment_step<Input>(
    config: MutationStepConfig<Input, AddCommentOperation>,
) -> Result<MutationStep<Input, AddCommentOperation>, ValidationError> {
    if config.connection.provider != "atlassian" {
        return Err(ValidationError::new(
            "Confluence connection provider differs",
        ));
    }
    MutationStep::new(config)
}

impl Mutation for AddCommentOperation {
    type Input = AddCommentInput;
    type Output = AddCommentOutput;

    fn definition(&self) -> MutationDefinition {
        AddComment::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let requested = AddCommentOutput {
            page_id: input.page_id.trim().into(),
            ..Default::default()
        };
        if !valid_id(&requested.page_id) {
            return branch(
                "defect",
                requested,
                FailureKind::Validation,
                "pageId must be a numeric Confluence ID",
                Receipt::default(),
            );
        }
        let storage = match written_body::convert(&input.body, &input.body_format) {
            Ok(storage) => storage,
            Err(message) => {
                return branch(
                    "defect",
                    requested,
                    FailureKind::Validation,
                    message,
                    Receipt::default(),
                );
            }
        };
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return branch(
                "defect",
                requested,
                FailureKind::LocalDefect,
                "Confluence comment checkpoint could not start",
                Receipt::default(),
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return checkpoint_retry(0.0);
        }
        let has_prior_send = decision.prior_send_upper_bound > 0;
        let mut session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(error) => {
                if decision.kind == DecisionKind::SendAllowed
                    && !has_prior_send
                    && fence.record_not_sent().is_err()
                {
                    return checkpoint_retry(match error {
                        ReadError::Retry(_, _, delay) => delay,
                        _ => 0.0,
                    });
                }
                return match error {
                    ReadError::Retry(kind, message, delay) => {
                        MutationAttempt::retry(failure(kind, message), delay)
                    }
                    ReadError::Branch(_, kind, message) => refusal(
                        has_prior_send,
                        "defect",
                        requested,
                        kind,
                        message,
                        Receipt::default(),
                    ),
                };
            }
        };
        let now = SystemTime::now();
        let first_attempt = call.first_attempt_at().map_or(now, |time| time.min(now));
        let comparison = CommentComparison {
            page_id: &requested.page_id,
            text: written_body::comparison(&storage),
            earliest_nanos: Rfc3339NanoTimestamp::from_system_time_utc(first_attempt)
                .unix_nanoseconds()
                - 60_000_000_000,
        };
        let has_recorded_id = decision
            .marker
            .is_some_and(|marker| !marker.provider_id.is_empty());
        if decision.kind != DecisionKind::SendAllowed || has_prior_send || has_recorded_id {
            let (read, receipt) = comparison.read(&self.0, call, &mut session);
            match read {
                Ok(Some(comment)) => return added(requested, &comment, true, receipt),
                Err(ReadError::Retry(kind, message, delay)) => {
                    return MutationAttempt::retry(failure(kind, message), delay);
                }
                Err(ReadError::Branch(_, FailureKind::NotFound, message)) => {
                    return MutationAttempt::uncertain(
                        requested,
                        failure(FailureKind::NotFound, message),
                        receipt,
                    );
                }
                _ if decision.kind == DecisionKind::ReadBackRequired || has_recorded_id => {
                    return MutationAttempt::uncertain(
                        requested,
                        failure(
                            FailureKind::Transport,
                            "The page does not confirm any earlier send of the comment",
                        ),
                        receipt,
                    );
                }
                _ => {}
            }
        }
        let body = json!({"pageId": requested.page_id, "body": {"representation": "storage", "value": storage}}).to_string();
        let outcome = match fence.dispatch(|deadline| {
            self.0.write(
                call,
                &mut session,
                "POST",
                "/wiki/api/v2/footer-comments",
                body.as_bytes(),
                Some(deadline),
            )
        }) {
            Ok(outcome) => outcome,
            Err(FenceError::DispatchNotAllowed) => {
                return refusal(
                    has_prior_send,
                    "defect",
                    requested,
                    FailureKind::LocalDefect,
                    "Confluence comment dispatch was not allowed",
                    Receipt::default(),
                );
            }
            Err(_) => return checkpoint_retry(0.0),
        };
        match outcome {
            WriteOutcome::Accepted(document, receipt) => {
                let cause = match document {
                    Ok(comment) => match comment["id"].as_str().filter(|id| valid_id(id)) {
                        Some(id) => {
                            // An accepted ID confirms the write even if recording it fails.
                            let _ = fence.record_provider_id(id);
                            return added(requested, &comment, false, receipt);
                        }
                        None => FailureKind::Protocol,
                    },
                    Err(kind) => kind,
                };
                let (read, receipt) = comparison.read(&self.0, call, &mut session);
                if let Ok(Some(comment)) = read {
                    return added(requested, &comment, true, receipt);
                }
                MutationAttempt::uncertain(
                    requested,
                    failure(
                        cause,
                        "Confluence accepted the comment but the page does not confirm it",
                    ),
                    receipt,
                )
            }
            WriteOutcome::Refused(status, receipt) => {
                if !has_prior_send && fence.record_can_resend().is_err() {
                    return checkpoint_retry(0.0);
                }
                let selected_branch = if status == 404 {
                    "notFound"
                } else {
                    "providerRejected"
                };
                refusal(
                    has_prior_send,
                    selected_branch,
                    requested,
                    status_kind(status),
                    "Confluence rejected the comment",
                    receipt,
                )
            }
            WriteOutcome::NotApplied(kind, delay) => {
                if fence.record_can_resend().is_err() {
                    return checkpoint_retry(delay);
                }
                MutationAttempt::retry(failure(kind, "Confluence did not write the comment"), delay)
            }
            WriteOutcome::Ambiguous(kind, delay) => MutationAttempt::retry(
                failure(kind, "The outcome of the Confluence comment is unknown"),
                delay.max(5.0),
            ),
        }
    }
}

struct CommentComparison<'a> {
    page_id: &'a str,
    text: Option<String>,
    earliest_nanos: i128,
}

impl CommentComparison<'_> {
    fn read(
        &self,
        client: &Client,
        call: &Call<'_>,
        session: &mut Session,
    ) -> (Result<Option<Value>, ReadError>, Receipt) {
        let path = format!(
            "/wiki/api/v2/pages/{}/footer-comments?body-format=storage&limit=25&sort=-created-date",
            self.page_id
        );
        let reply = match client.get(call, session, &path) {
            Ok(reply) => reply,
            Err(error) => return (Err(error), Receipt::default()),
        };
        let receipt = reply.receipt();
        let comment = reply.document.map(|document| {
            document["results"]
                .as_array()
                .and_then(|results| results.iter().find(|result| self.matches(result)))
                .cloned()
        });
        (comment, receipt)
    }

    fn matches(&self, comment: &Value) -> bool {
        comment["id"].as_str().is_some_and(valid_id)
            && timestamp(comment)
                .is_some_and(|created_at| created_at.unix_nanoseconds() >= self.earliest_nanos)
            && self.text.as_ref().is_some_and(|text| {
                comment["body"]["storage"]["value"]
                    .as_str()
                    .and_then(written_body::comparison)
                    .as_ref()
                    == Some(text)
            })
    }
}

fn added(
    mut output: AddCommentOutput,
    comment: &Value,
    is_read_back: bool,
    mut receipt: Receipt,
) -> MutationAttempt<AddCommentOutput> {
    output.comment_id = comment["id"].as_str().unwrap_or_default().into();
    output.created_at = timestamp(comment).unwrap_or_default();
    output.is_confirmed_by_read_back = is_read_back;
    receipt.provider_object_id.clone_from(&output.comment_id);
    MutationAttempt::branch("added", output, receipt, None)
}

fn timestamp(comment: &Value) -> Option<Rfc3339NanoTimestamp> {
    Rfc3339NanoTimestamp::from_wire(comment["version"]["createdAt"].as_str()?).ok()
}

fn refusal(
    has_prior_send: bool,
    selected_branch: &str,
    output: AddCommentOutput,
    kind: FailureKind,
    message: &str,
    receipt: Receipt,
) -> MutationAttempt<AddCommentOutput> {
    if has_prior_send {
        return MutationAttempt::uncertain(output, failure(kind, message), receipt);
    }
    branch(selected_branch, output, kind, message, receipt)
}

fn branch(
    selected_branch: &str,
    output: AddCommentOutput,
    kind: FailureKind,
    message: &str,
    receipt: Receipt,
) -> MutationAttempt<AddCommentOutput> {
    MutationAttempt::branch(
        selected_branch,
        output,
        receipt,
        Some(failure(kind, message)),
    )
}

fn checkpoint_retry(delay: f64) -> MutationAttempt<AddCommentOutput> {
    MutationAttempt::retry(
        failure(
            FailureKind::Availability,
            "Confluence comment checkpoint is unavailable",
        ),
        delay,
    )
}

fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "confluence", OPERATION, message)
}
