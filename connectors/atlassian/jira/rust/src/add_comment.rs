// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    adf::document_from_text,
    client::{ReadError, Response, Session, status_kind},
    generated_definitions::AddComment,
    issue::{FIELD_ID, NUMERIC_ID, issue_id_or_key, jira_time},
    queries::{call_receipt, check_provider},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp,
    ValidationError,
    singledispatch::{DecisionKind, Fence, FenceError},
};
use serde::{Deserialize, Serialize, de::DeserializeOwned};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::sync::Arc;

const OPERATION: &str = "addComment";
const CALL_PROPERTY: &str = "dex.connector.call";

/// One plain-text comment to add to a Jira issue.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentInput {
    /// Issue key such as OPS-441 or a numeric issue ID.
    pub issue_id_or_key: String,
    /// Up to 32767 characters. Blank lines split paragraphs and other breaks are preserved.
    pub body: String,
}

/// Jira's stored comment identity or the original issue for a non-success branch.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentOutput {
    /// Requested issue key or ID.
    pub issue_id_or_key: String,
    /// Numeric ID of the stored comment. Empty if the write was not confirmed.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub comment_id: String,
    /// Atlassian account ID of the author, when supplied by Jira.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub author_account_id: String,
    /// Creation time in UTC. The zero timestamp means Jira supplied no usable time.
    pub created_at: Rfc3339NanoTimestamp,
    /// Sorted Jira field IDs from a confirmed write refusal.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub rejected_field_ids: Vec<String>,
}

/// A fenced Jira comment Mutation. Uses the Call ID property to reconcile retries.
pub struct AddCommentOperation(Arc<Client>);

impl Client {
    /// Bind the addComment Mutation to this Jira connection.
    pub fn add_comment(self: &Arc<Self>) -> AddCommentOperation {
        AddCommentOperation(self.clone())
    }
}

/// Bind addComment to a Dex Step with an Atlassian connection.
pub fn new_add_comment_step<Input>(
    config: MutationStepConfig<Input, AddCommentOperation>,
) -> Result<MutationStep<Input, AddCommentOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

type Attempt = MutationAttempt<AddCommentOutput>;

impl Mutation for AddCommentOperation {
    type Input = AddCommentInput;
    type Output = AddCommentOutput;

    fn definition(&self) -> MutationDefinition {
        AddComment::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        let mut output = AddCommentOutput {
            issue_id_or_key: input.issue_id_or_key.clone(),
            ..Default::default()
        };
        let Some(issue) = issue_id_or_key(&input.issue_id_or_key) else {
            return validation_defect(
                output,
                "Jira issueIdOrKey must be an issue key or numeric ID",
            );
        };
        output.issue_id_or_key = issue.into();
        let document = match document_from_text(&input.body) {
            Ok(document) => document,
            Err(message) => return validation_defect(output, message),
        };
        let Ok(fence) = Fence::new(
            call,
            self.definition().step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return MutationAttempt::branch(
                "defect",
                output,
                Receipt::default(),
                Some(failure(
                    FailureKind::LocalDefect,
                    "Jira dispatch fence could not be constructed",
                )),
            );
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return checkpoint_retry(0.0);
        }
        let provider_id = decision
            .marker
            .as_ref()
            .map_or("", |marker| marker.provider_id.as_str());
        let has_prior_send = decision.prior_send_upper_bound > 0;
        let needs_read_back =
            has_prior_send || !provider_id.is_empty() || decision.kind != DecisionKind::SendAllowed;
        let session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(error) => {
                if !needs_read_back && fence.record_not_sent().is_err() {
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
                        output,
                        failure(kind, message),
                        Receipt::default(),
                    ),
                };
            }
        };
        let mut write = CommentWrite {
            client: &self.0,
            call,
            session,
            path: format!("/issue/{issue}/comment"),
            marker: format!("{:x}", Sha256::digest(call.id.as_str().as_bytes())),
            receipt: call_receipt(call),
            output,
        };
        if needs_read_back {
            match write.find(provider_id) {
                Ok(Some(comment)) => return write.added(comment),
                Err(ReadBackRetry) => return read_back_retry(),
                Ok(None)
                    if decision.kind == DecisionKind::ReadBackRequired
                        || !provider_id.is_empty() =>
                {
                    return MutationAttempt::uncertain(
                        write.output,
                        failure(
                            FailureKind::Availability,
                            "Jira comment dispatch may have succeeded",
                        ),
                        write.receipt,
                    );
                }
                Ok(None) => {}
            }
        }
        write.dispatch(&fence, document, decision.prior_send_upper_bound)
    }
}

struct CommentWrite<'a, 'attempt> {
    client: &'a Client,
    call: &'a Call<'attempt>,
    session: Session,
    path: String,
    marker: String,
    receipt: Receipt,
    output: AddCommentOutput,
}

impl CommentWrite<'_, '_> {
    fn dispatch(mut self, fence: &Fence<'_>, document: Value, prior_sends: u32) -> Attempt {
        let body = json!({
            "body": document,
            "properties": [{"key": CALL_PROPERTY, "value": self.marker}],
        })
        .to_string();
        let outcome = fence.dispatch(|deadline| {
            self.client.exchange_site(
                self.call,
                &mut self.session,
                "POST",
                &self.path,
                Some(body.as_bytes()),
                Some(deadline),
            )
        });
        let has_prior_send = prior_sends > 0;
        let can_resend = prior_sends + 1 < self.call.max_sends();
        let response = match outcome {
            Ok(Ok(response)) => response,
            Ok(Err(error)) if error.is_provably_not_sent() => {
                return retry_with_checkpoint(
                    fence,
                    FailureKind::Transport,
                    "Jira could not be reached, so no comment was written",
                    0.0,
                );
            }
            Ok(Err(_)) => {
                return self.reconcile(
                    failure(FailureKind::Transport, "Jira comment outcome is unknown"),
                    can_resend,
                    false,
                );
            }
            Err(FenceError::DispatchNotAllowed) => {
                return refusal(
                    has_prior_send,
                    "defect",
                    self.output,
                    failure(FailureKind::LocalDefect, "Jira dispatch was not allowed"),
                    self.receipt,
                );
            }
            Err(_) => return checkpoint_retry(0.0),
        };
        self.receipt.provider_request_id = response.id;
        match response.status {
            200..=299 => self.accepted(fence, response.body),
            429 => retry_with_checkpoint(fence, FailureKind::RateLimit, "Jira rate limited the comment before writing it", response.delay),
            503 => retry_with_checkpoint(fence, FailureKind::Availability, "Jira comment is temporarily unavailable", response.delay),
            status if response.body.is_err() => self.reconcile(
                failure(FailureKind::Transport, format!("Jira comment outcome is unknown after HTTP {status} with an unreadable body")),
                can_resend,
                false,
            ),
            401 if self.client.refresh_rejected(self.call, &mut self.session) => retry_with_checkpoint(
                fence, FailureKind::Authentication, "Jira access token was refreshed for retry", 0.0,
            ),
            status @ (400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) => {
                if status != 404 {
                    self.output.rejected_field_ids = rejected_fields(response.body.ok().flatten());
                }
                if !has_prior_send && fence.record_can_resend().is_err() {
                    return checkpoint_retry(0.0);
                }
                let branch = if status == 404 { "notFound" } else { "providerRejected" };
                let mut message = format!("Jira rejected the comment with HTTP {status}");
                if !self.output.rejected_field_ids.is_empty() {
                    message.push_str(&format!(" (fields: {})", self.output.rejected_field_ids.join(", ")));
                }
                refusal(
                    has_prior_send,
                    branch,
                    self.output,
                    failure(status_kind(status), message),
                    self.receipt,
                )
            }
            status => self.reconcile(
                failure(FailureKind::Availability, format!("Jira comment outcome is unknown after HTTP {status}")),
                can_resend,
                false,
            ),
        }
    }

    fn accepted(self, fence: &Fence<'_>, body: Result<Option<Value>, FailureKind>) -> Attempt {
        let kind = match body {
            Ok(document) => {
                if let Some(comment) = decode::<Comment>(document)
                    && NUMERIC_ID.is_match(&comment.id)
                {
                    // A missing identity checkpoint cannot authorize another send.
                    let _checkpoint = fence.record_provider_id(&comment.id);
                    return self.added(comment);
                }
                FailureKind::Protocol
            }
            Err(kind) => kind,
        };
        self.reconcile(
            failure(
                kind,
                "Jira accepted the comment but returned an unusable comment response",
            ),
            false,
            true,
        )
    }

    fn reconcile(mut self, reason: Failure, can_resend: bool, has_accepted: bool) -> Attempt {
        match self.find("") {
            Ok(Some(comment)) => self.added(comment),
            Err(ReadBackRetry) if !has_accepted => read_back_retry(),
            Ok(None) if can_resend => MutationAttempt::retry(reason, 0.0),
            _ => MutationAttempt::uncertain(self.output, reason, self.receipt),
        }
    }

    fn find(&mut self, provider_id: &str) -> Result<Option<Comment>, ReadBackRetry> {
        if !provider_id.is_empty() {
            if !NUMERIC_ID.is_match(provider_id) {
                return Ok(None);
            }
            let path = format!("{}/{provider_id}?expand=properties", self.path);
            let candidate =
                decode::<Comment>(self.read(&path)?).filter(|comment| comment.id == provider_id);
            return match candidate {
                Some(comment) if self.confirms(&comment)? => Ok(Some(comment)),
                _ => Ok(None),
            };
        }
        let path = format!(
            "{}?expand=properties&maxResults=50&orderBy=-created",
            self.path
        );
        let Some(page) = decode::<CommentPage>(self.read(&path)?) else {
            return Ok(None);
        };
        for candidate in page.comments.unwrap_or_default() {
            if NUMERIC_ID.is_match(&candidate.id) && self.confirms(&candidate)? {
                return Ok(Some(candidate));
            }
        }
        Ok(None)
    }

    fn confirms(&mut self, candidate: &Comment) -> Result<bool, ReadBackRetry> {
        let properties = candidate.properties.as_deref().unwrap_or_default();
        if !properties.is_empty() {
            return Ok(properties.iter().any(|property| {
                property.key == CALL_PROPERTY && property.value.eq_ignore_ascii_case(&self.marker)
            }));
        }
        let path = format!("/comment/{}/properties/{CALL_PROPERTY}", candidate.id);
        let property = decode::<Property>(self.read(&path)?);
        Ok(property.is_some_and(|property| property.value.eq_ignore_ascii_case(&self.marker)))
    }

    fn read(&mut self, path: &str) -> Result<Option<Value>, ReadBackRetry> {
        let response =
            self.client
                .exchange_site(self.call, &mut self.session, "GET", path, None, None);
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

    fn added(mut self, comment: Comment) -> Attempt {
        self.receipt.provider_object_id = comment.id.clone();
        self.output.comment_id = comment.id;
        self.output.author_account_id = comment
            .author
            .and_then(|author| author.account_id)
            .unwrap_or_default();
        self.output.created_at = jira_time(comment.created.as_deref()).unwrap_or_default();
        MutationAttempt::branch("added", self.output, self.receipt, None)
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Comment {
    id: String,
    created: Option<String>,
    author: Option<CommentAuthor>,
    properties: Option<Vec<Property>>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct CommentAuthor {
    account_id: Option<String>,
}

#[derive(Deserialize)]
struct CommentPage {
    comments: Option<Vec<Comment>>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Property {
    key: String,
    value: String,
}

struct ReadBackRetry;

fn decode<T: DeserializeOwned>(document: Option<Value>) -> Option<T> {
    serde_json::from_value(document?).ok()
}

fn rejected_fields(document: Option<Value>) -> Vec<String> {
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

fn refusal(
    has_prior_send: bool,
    branch: &str,
    output: AddCommentOutput,
    reason: Failure,
    receipt: Receipt,
) -> Attempt {
    if has_prior_send {
        MutationAttempt::uncertain(output, reason, receipt)
    } else {
        MutationAttempt::branch(branch, output, receipt, Some(reason))
    }
}

fn validation_defect(output: AddCommentOutput, message: &'static str) -> Attempt {
    MutationAttempt::branch(
        "defect",
        output,
        Receipt::default(),
        Some(failure(FailureKind::Validation, message)),
    )
}

fn failure(kind: FailureKind, message: impl Into<String>) -> Failure {
    Failure::new(kind, "jira", OPERATION, message)
}

fn checkpoint_retry(delay: f64) -> Attempt {
    MutationAttempt::retry(
        failure(
            FailureKind::Availability,
            "Jira dispatch checkpoint is unavailable",
        ),
        delay,
    )
}

fn read_back_retry() -> Attempt {
    MutationAttempt::retry(
        failure(
            FailureKind::Availability,
            "Jira comment read-back is temporarily unavailable",
        ),
        0.0,
    )
}

fn retry_with_checkpoint(
    fence: &Fence<'_>,
    kind: FailureKind,
    message: &'static str,
    delay: f64,
) -> Attempt {
    if fence.record_can_resend().is_err() {
        return checkpoint_retry(delay);
    }
    MutationAttempt::retry(failure(kind, message), delay)
}
