// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions,
    issue_dispatch::{
        Creation, ReadBack, ReadBackConnection, ReadBackFailure, call_marker, create, marked_body,
        saved_number,
    },
    issue_updates::issue_label_inputs,
    issues::IssueRecord,
    reads::{bounded, is_login, null_as_default, require_provider, safe_url},
    repository_page::{
        AccountRecord, MAXIMUM_LABEL_BYTES, MAXIMUM_LOGIN_BYTES, MAXIMUM_TITLE_BYTES,
        bounded_names, defect, link_relation_page, next_page, repository,
    },
    transport::RequestFailure,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

const ISSUE: &str = "createIssue";
const COMMENT: &str = "createIssueComment";
const MAX_READ_BACK_PAGES: usize = 5;

/// Create one GitHub issue.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateIssueInput {
    /// GitHub login that owns the repository.
    pub owner: String,
    /// Repository name without its owner.
    pub repository: String,
    /// Single-line title with at most 256 Unicode characters after trimming.
    pub title: String,
    /// Markdown body within GitHub's 65,536-character limit, including a hidden read-back marker.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub body: String,
    /// Up to 100 label names of at most 50 characters each. GitHub requires push access to apply them.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<String>,
    /// Up to 10 GitHub logins. GitHub requires push access to assign them.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub assignees: Vec<String>,
}

/// Created issue metadata. Other branches echo the requested owner, repository, and title.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreatedIssue {
    /// Requested GitHub repository owner.
    pub owner: String,
    /// Requested repository name.
    pub repository: String,
    /// Title returned by GitHub or the requested title on other branches.
    pub title: String,
    /// Issue number within the repository.
    #[serde(skip_serializing_if = "is_zero")]
    pub number: i64,
    /// Numeric GitHub REST issue ID.
    #[serde(skip_serializing_if = "is_zero")]
    pub id: i64,
    /// Global GitHub node ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub node_id: String,
    /// GitHub web URL when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// State reported by GitHub.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state: String,
    /// UTC creation time.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub created_at: Option<Rfc3339NanoTimestamp>,
    /// Labels GitHub applied.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<String>,
    /// GitHub logins actually assigned.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub assignees: Vec<String>,
}

/// Add one comment to a GitHub issue.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateIssueCommentInput {
    /// GitHub login that owns the repository.
    pub owner: String,
    /// Repository name without its owner.
    pub repository: String,
    /// Positive issue number within the repository.
    pub issue_number: i64,
    /// Nonblank Markdown within GitHub's 65,536-character limit, including a hidden read-back marker.
    pub body: String,
}

/// Created comment metadata. Other branches echo the requested issue number.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreatedIssueComment {
    /// Requested issue number within the repository.
    pub issue_number: i64,
    /// Numeric GitHub REST comment ID.
    #[serde(skip_serializing_if = "is_zero")]
    pub comment_id: i64,
    /// GitHub web URL when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// UTC creation time.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub created_at: Option<Rfc3339NanoTimestamp>,
}

impl Client {
    /// Bind the Mutation that creates an issue with bounded resend and read-back.
    pub fn create_issue(self: &Arc<Self>) -> CreateIssueOperation {
        CreateIssueOperation(self.clone())
    }

    /// Bind the Mutation that posts an issue comment with bounded resend and read-back.
    pub fn create_issue_comment(self: &Arc<Self>) -> CreateIssueCommentOperation {
        CreateIssueCommentOperation(self.clone())
    }
}

/// Create one issue using the stable Call ID to reconcile earlier sends.
pub struct CreateIssueOperation(Arc<Client>);

impl Mutation for CreateIssueOperation {
    type Input = CreateIssueInput;
    type Output = CreatedIssue;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateIssue::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let requested = CreatedIssue {
            owner: input.owner.trim().into(),
            repository: input.repository.trim().into(),
            title: input.title.trim().into(),
            ..Default::default()
        };
        let marker = call_marker(call);
        let payload = match issue_payload(input, &requested, &marker) {
            Ok(payload) => payload,
            Err(error) => return error.mutation(ISSUE, requested),
        };
        let operation = IssueCreation {
            path: format!("/repos/{}/{}/issues", requested.owner, requested.repository),
            requested,
            marker,
        };
        create(
            &self.0,
            call,
            operation,
            &payload,
            self.definition().step_defaults.execute_method_timeout,
        )
    }
}

/// Post one issue comment using the stable Call ID to reconcile earlier sends.
pub struct CreateIssueCommentOperation(Arc<Client>);

impl Mutation for CreateIssueCommentOperation {
    type Input = CreateIssueCommentInput;
    type Output = CreatedIssueComment;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateIssueComment::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let requested = CreatedIssueComment {
            issue_number: input.issue_number.max(0),
            ..Default::default()
        };
        let Ok((owner, name)) = repository(&input.owner, &input.repository) else {
            return defect().mutation(COMMENT, requested);
        };
        let marker = call_marker(call);
        let Some(body) = marked_body(&input.body, &marker)
            .filter(|_| input.issue_number > 0 && !input.body.trim().is_empty())
        else {
            return defect().mutation(COMMENT, requested);
        };
        let payload = match encode(&CommentPayload { body }) {
            Ok(payload) => payload,
            Err(error) => return error.mutation(COMMENT, requested),
        };
        let issues_path = format!("/repos/{owner}/{name}/issues");
        let operation = CommentCreation {
            path: format!("{issues_path}/{}/comments", input.issue_number),
            issues_path,
            requested,
            marker,
        };
        create(
            &self.0,
            call,
            operation,
            &payload,
            self.definition().step_defaults.execute_method_timeout,
        )
    }
}

/// Build a typed GitHub issue creation Step.
pub fn new_create_issue_step<I>(
    config: MutationStepConfig<I, CreateIssueOperation>,
) -> Result<MutationStep<I, CreateIssueOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

/// Build a typed GitHub issue comment creation Step.
pub fn new_create_issue_comment_step<I>(
    config: MutationStepConfig<I, CreateIssueCommentOperation>,
) -> Result<MutationStep<I, CreateIssueCommentOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

struct IssueCreation {
    path: String,
    requested: CreatedIssue,
    marker: String,
}

impl Creation for IssueCreation {
    type Record = IssueRecord;
    type Output = CreatedIssue;

    fn operation(&self) -> &'static str {
        ISSUE
    }
    fn path(&self) -> &str {
        &self.path
    }
    fn requested(self) -> Self::Output {
        self.requested
    }

    fn record(&self, body: &[u8]) -> Option<IssueRecord> {
        serde_json::from_slice(body).ok().filter(valid_issue)
    }

    fn provider_id(record: &IssueRecord) -> String {
        record.number.to_string()
    }

    fn confirmed(self, issue: IssueRecord, receipt: &mut Receipt) -> CreatedIssue {
        receipt.provider_object_id = issue.node_id.clone();
        CreatedIssue {
            title: bounded(&issue.title, MAXIMUM_TITLE_BYTES),
            number: issue.number,
            id: issue.id.max(0),
            node_id: issue.node_id,
            url: safe_url(&issue.html_url),
            state: bounded(&issue.state, 32),
            created_at: issue.created_at.map(|value| value.to_utc()),
            labels: bounded_names(
                issue.labels.into_iter().map(|label| label.name),
                MAXIMUM_LABEL_BYTES,
            ),
            assignees: bounded_names(
                issue.assignees.into_iter().map(|account| account.login),
                MAXIMUM_LOGIN_BYTES,
            ),
            ..self.requested
        }
    }

    fn read_back(
        &self,
        connection: &ReadBackConnection<'_, '_>,
        saved: &str,
    ) -> Result<ReadBack<IssueRecord>, ReadBackFailure> {
        if !saved.is_empty() {
            let Some(number) = saved_number(saved) else {
                return Err(ReadBackFailure::unverifiable(Receipt::default()));
            };
            let response = connection.get(&format!("{}/{number}", self.path), [])?;
            return Ok(match self.record(&response.body) {
                Some(record) if record.number == number => {
                    ReadBack::Found(record, response.receipt())
                }
                _ => return Err(ReadBackFailure::unverifiable(response.receipt())),
            });
        }
        let account = connection.account()?;
        let mut receipt = Receipt::default();
        for page in 1..=MAX_READ_BACK_PAGES as i64 {
            let response = connection.get(
                &self.path,
                [
                    ("creator", account.clone()),
                    ("state", "all".into()),
                    ("sort", "created".into()),
                    ("direction", "desc".into()),
                    ("per_page", "30".into()),
                    ("page", page.to_string()),
                ],
            )?;
            receipt = response.receipt();
            let records: Option<Vec<IssueRecord>> = serde_json::from_slice(&response.body)
                .map_err(|_| ReadBackFailure::unverifiable(receipt.clone()))?;
            if let Some(record) = records.unwrap_or_default().into_iter().find(|record| {
                record.pull_request.is_none()
                    && valid_issue(record)
                    && record.body.contains(&self.marker)
                    && record
                        .user
                        .as_ref()
                        .is_some_and(|user| user.login.eq_ignore_ascii_case(&account))
            }) {
                return Ok(ReadBack::Found(record, receipt));
            }
            match next_page(response.link_headers(), page) {
                Some(0) => break,
                Some(_) => {}
                None => return Err(ReadBackFailure::unverifiable(receipt)),
            }
        }
        Ok(ReadBack::Missing(receipt))
    }
}

struct CommentCreation {
    path: String,
    issues_path: String,
    requested: CreatedIssueComment,
    marker: String,
}

impl Creation for CommentCreation {
    type Record = CommentRecord;
    type Output = CreatedIssueComment;

    fn operation(&self) -> &'static str {
        COMMENT
    }
    fn path(&self) -> &str {
        &self.path
    }
    fn requested(self) -> Self::Output {
        self.requested
    }

    fn record(&self, body: &[u8]) -> Option<CommentRecord> {
        serde_json::from_slice(body)
            .ok()
            .filter(CommentRecord::is_valid)
    }

    fn provider_id(record: &CommentRecord) -> String {
        record.id.to_string()
    }

    fn confirmed(self, comment: CommentRecord, receipt: &mut Receipt) -> CreatedIssueComment {
        receipt.provider_object_id = comment.id.to_string();
        CreatedIssueComment {
            comment_id: comment.id,
            url: safe_url(&comment.html_url),
            created_at: comment.created_at.map(|value| value.to_utc()),
            ..self.requested
        }
    }

    fn read_back(
        &self,
        connection: &ReadBackConnection<'_, '_>,
        saved: &str,
    ) -> Result<ReadBack<CommentRecord>, ReadBackFailure> {
        if !saved.is_empty() {
            let Some(id) = saved_number(saved) else {
                return Err(ReadBackFailure::unverifiable(Receipt::default()));
            };
            let response = connection.get(&format!("{}/comments/{id}", self.issues_path), [])?;
            return Ok(match self.record(&response.body) {
                Some(record) if record.id == id => ReadBack::Found(record, response.receipt()),
                _ => return Err(ReadBackFailure::unverifiable(response.receipt())),
            });
        }
        let account = connection.account()?;
        let mut page = 1;
        let mut receipt = Receipt::default();
        for _ in 0..MAX_READ_BACK_PAGES {
            let response = connection.get(
                &self.path,
                [("per_page", "100".into()), ("page", page.to_string())],
            )?;
            receipt = response.receipt();
            let records: Option<Vec<CommentRecord>> = serde_json::from_slice(&response.body)
                .map_err(|_| ReadBackFailure::unverifiable(receipt.clone()))?;
            if let Some(record) = records.unwrap_or_default().into_iter().find(|record| {
                record.is_valid()
                    && record.body.contains(&self.marker)
                    && record
                        .user
                        .as_ref()
                        .is_some_and(|user| user.login.eq_ignore_ascii_case(&account))
            }) {
                return Ok(ReadBack::Found(record, receipt));
            }
            if page == 1 {
                let Some(last) = link_relation_page(response.link_headers(), "last") else {
                    return Err(ReadBackFailure::unverifiable(receipt));
                };
                page = last;
            } else {
                page -= 1;
            }
            if page <= 1 {
                break;
            }
        }
        Ok(ReadBack::Missing(receipt))
    }
}

fn valid_issue(issue: &IssueRecord) -> bool {
    issue.number > 0
        && !issue.node_id.is_empty()
        && issue.node_id.len() <= 128
        && !issue.state.trim().is_empty()
        && issue
            .created_at
            .as_ref()
            .is_some_and(|value| !value.is_zero())
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct CommentRecord {
    #[serde(deserialize_with = "null_as_default")]
    id: i64,
    #[serde(deserialize_with = "null_as_default")]
    body: String,
    #[serde(deserialize_with = "null_as_default")]
    html_url: String,
    user: Option<AccountRecord>,
    created_at: Option<Rfc3339NanoTimestamp>,
}

impl CommentRecord {
    fn is_valid(&self) -> bool {
        self.id > 0
            && self
                .created_at
                .as_ref()
                .is_some_and(|value| !value.is_zero())
    }
}

#[derive(Serialize)]
struct IssuePayload<'a> {
    title: &'a str,
    body: String,
    #[serde(skip_serializing_if = "Vec::is_empty")]
    labels: Vec<&'a str>,
    #[serde(skip_serializing_if = "Vec::is_empty")]
    assignees: Vec<&'a str>,
}

fn issue_payload(
    input: &CreateIssueInput,
    requested: &CreatedIssue,
    marker: &str,
) -> Result<Vec<u8>, RequestFailure> {
    repository(&requested.owner, &requested.repository)?;
    if requested.title.is_empty()
        || requested.title.chars().count() > 256
        || requested.title.chars().any(char::is_control)
        || input.assignees.len() > 10
    {
        return Err(defect());
    }
    let body = marked_body(&input.body, marker).ok_or_else(defect)?;
    let labels = issue_label_inputs(&input.labels)?;
    let assignees: Vec<_> = input
        .assignees
        .iter()
        .map(|assignee| assignee.trim())
        .collect();
    if assignees.iter().any(|login| !is_login(login)) {
        return Err(defect());
    }
    encode(&IssuePayload {
        title: &requested.title,
        body,
        labels,
        assignees,
    })
}

#[derive(Serialize)]
struct CommentPayload {
    body: String,
}

fn encode(value: &impl Serialize) -> Result<Vec<u8>, RequestFailure> {
    serde_json::to_vec(value)
        .map_err(|_| RequestFailure::branch("defect", FailureKind::LocalDefect, Receipt::default()))
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
