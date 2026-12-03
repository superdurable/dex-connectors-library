// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions,
    issues::IssueRecord,
    reads::{bounded, require_provider, safe_url},
    repository_page::{
        LabelRecord, MAXIMUM_LABEL_BYTES, MAXIMUM_LABELS, bounded_names, defect, repository,
    },
    transport::{RequestFailure, Response},
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

const SET_STATE: &str = "setIssueState";
const REPLACE_LABELS: &str = "replaceIssueLabels";

/// Open issue state.
pub const ISSUE_STATE_OPEN: &str = "open";
/// Closed issue state.
pub const ISSUE_STATE_CLOSED: &str = "closed";
/// Close an issue as completed.
pub const ISSUE_STATE_REASON_COMPLETED: &str = "completed";
/// Close an issue as not planned.
pub const ISSUE_STATE_REASON_NOT_PLANNED: &str = "not_planned";
/// Reopen a closed issue.
pub const ISSUE_STATE_REASON_REOPENED: &str = "reopened";

/// Set one existing GitHub issue to an absolute state.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SetIssueStateInput {
    /// GitHub login that owns the repository.
    pub owner: String,
    /// Repository name without its owner.
    pub repository: String,
    /// Positive issue number within the repository.
    pub issue_number: i64,
    /// Open or closed. Surrounding whitespace is ignored.
    pub state: String,
    /// Closed accepts completed or not_planned. Open accepts reopened. Empty uses GitHub's default.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state_reason: String,
}

/// The resulting issue state. Definite failures carry only the requested issue number.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdatedIssueState {
    /// Issue number within the repository.
    pub number: i64,
    /// GitHub web URL when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// Open or closed as returned by GitHub.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state: String,
    /// State reason when returned by GitHub.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state_reason: String,
    /// Last update time in UTC on success.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub updated_at: Option<Rfc3339NanoTimestamp>,
}

/// Replace the complete set of labels on one existing GitHub issue.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReplaceIssueLabelsInput {
    /// GitHub login that owns the repository.
    pub owner: String,
    /// Repository name without its owner.
    pub repository: String,
    /// Positive issue number within the repository.
    pub issue_number: i64,
    /// Up to 100 label names, each 1 to 50 characters after trimming. Empty clears every label.
    pub labels: Vec<String>,
}

/// The resulting issue labels. Definite failures carry the requested number and an empty array.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReplacedIssueLabels {
    /// Issue number within the repository.
    pub number: i64,
    /// Label names returned by GitHub, each bounded to 256 bytes.
    pub labels: Vec<String>,
    /// Web URL derived from the GitHub.com or GitHub Enterprise API base when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
}

impl Client {
    /// Bind the repeat-safe Mutation that closes or reopens an issue.
    pub fn set_issue_state(self: &Arc<Self>) -> SetIssueStateOperation {
        SetIssueStateOperation(self.clone())
    }

    /// Bind the repeat-safe Mutation that replaces the entire issue label set.
    pub fn replace_issue_labels(self: &Arc<Self>) -> ReplaceIssueLabelsOperation {
        ReplaceIssueLabelsOperation(self.clone())
    }

    fn update_issue(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        request: impl Serialize,
    ) -> Result<Response, RequestFailure> {
        let mut credentials = self.resolve_for_mutation(call)?;
        if !crate::credentials::can_write_issues(&credentials.auth_method) {
            return Err(RequestFailure::branch(
                "insufficientScope",
                FailureKind::Authorization,
                Receipt::default(),
            ));
        }
        let body = serde_json::to_vec(&request).map_err(|_| {
            RequestFailure::branch("defect", FailureKind::LocalDefect, Receipt::default())
        })?;
        let response = self
            .send_repeatable_request(
                call,
                &mut credentials,
                method,
                &format!("{}{path}", self.endpoint),
                Some(&body),
            )
            .map_err(RequestFailure::retry_after_unknown_write)?;
        self.classify(&response, response.receipt())
            .map_err(|failure| failure.after_absolute_write_status(response.status))?;
        Ok(response)
    }
}

/// Set the state of one issue. Retries resend the same absolute update.
pub struct SetIssueStateOperation(Arc<Client>);

impl Mutation for SetIssueStateOperation {
    type Input = SetIssueStateInput;
    type Output = UpdatedIssueState;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::SetIssueState::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.update(call, input) {
            Ok((issue, receipt)) => MutationAttempt::branch("updated", issue, receipt, None),
            Err(failure) => failure.mutation(
                SET_STATE,
                UpdatedIssueState {
                    number: input.issue_number.max(0),
                    ..Default::default()
                },
            ),
        }
    }
}

impl SetIssueStateOperation {
    fn update(
        &self,
        call: &Call<'_>,
        input: &SetIssueStateInput,
    ) -> Result<(UpdatedIssueState, Receipt), RequestFailure> {
        let (owner, name) = repository(&input.owner, &input.repository)?;
        let state = input.state.trim();
        let reason = input.state_reason.trim();
        if input.issue_number <= 0
            || !matches!(
                (state, reason),
                (ISSUE_STATE_OPEN, "" | ISSUE_STATE_REASON_REOPENED)
                    | (
                        ISSUE_STATE_CLOSED,
                        "" | ISSUE_STATE_REASON_COMPLETED | ISSUE_STATE_REASON_NOT_PLANNED
                    )
            )
        {
            return Err(defect());
        }
        let path = format!("/repos/{owner}/{name}/issues/{}", input.issue_number);
        let response = self.0.update_issue(
            call,
            "PATCH",
            &path,
            SetStateRequest {
                state,
                state_reason: reason,
            },
        )?;
        let issue: IssueRecord =
            serde_json::from_slice(&response.body).map_err(|_| invalid_answer())?;
        let updated_at = issue
            .updated_at
            .filter(|value| !value.is_zero())
            .ok_or_else(invalid_answer)?;
        if issue.number != input.issue_number || issue.state != state || issue.node_id.len() > 128 {
            return Err(invalid_answer());
        }
        let mut receipt = response.receipt();
        receipt.provider_object_id = issue.node_id;
        Ok((
            UpdatedIssueState {
                number: issue.number,
                url: safe_url(&issue.html_url),
                state: issue.state,
                state_reason: bounded(&issue.state_reason, 32),
                updated_at: Some(updated_at.to_utc()),
            },
            receipt,
        ))
    }
}

/// Replace all labels on one issue. Retries send the same full set.
pub struct ReplaceIssueLabelsOperation(Arc<Client>);

impl Mutation for ReplaceIssueLabelsOperation {
    type Input = ReplaceIssueLabelsInput;
    type Output = ReplacedIssueLabels;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::ReplaceIssueLabels::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        match self.update(call, input) {
            Ok((labels, receipt)) => MutationAttempt::branch("replaced", labels, receipt, None),
            Err(failure) => failure.mutation(
                REPLACE_LABELS,
                ReplacedIssueLabels {
                    number: input.issue_number.max(0),
                    ..Default::default()
                },
            ),
        }
    }
}

impl ReplaceIssueLabelsOperation {
    fn update(
        &self,
        call: &Call<'_>,
        input: &ReplaceIssueLabelsInput,
    ) -> Result<(ReplacedIssueLabels, Receipt), RequestFailure> {
        let (owner, name) = repository(&input.owner, &input.repository)?;
        if input.issue_number <= 0 {
            return Err(defect());
        }
        let labels = issue_label_inputs(&input.labels)?;
        let issue_path = format!("/{owner}/{name}/issues/{}", input.issue_number);
        let path = format!("/repos{issue_path}/labels");
        let response = self
            .0
            .update_issue(call, "PUT", &path, ReplaceLabelsRequest { labels })?;
        let provider_labels: Vec<LabelRecord> =
            serde_json::from_slice(&response.body).map_err(|_| invalid_answer())?;
        if provider_labels.len() > MAXIMUM_LABELS {
            return Err(invalid_answer());
        }
        Ok((
            ReplacedIssueLabels {
                number: input.issue_number,
                labels: bounded_names(
                    provider_labels.into_iter().map(|label| label.name),
                    MAXIMUM_LABEL_BYTES,
                ),
                url: issue_web_url(&self.0.endpoint, &issue_path).unwrap_or_default(),
            },
            response.receipt(),
        ))
    }
}

/// Build a typed issue-state Mutation Step for a GitHub connection.
pub fn new_set_issue_state_step<I>(
    config: MutationStepConfig<I, SetIssueStateOperation>,
) -> Result<MutationStep<I, SetIssueStateOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

/// Build a typed issue-label replacement Mutation Step for a GitHub connection.
pub fn new_replace_issue_labels_step<I>(
    config: MutationStepConfig<I, ReplaceIssueLabelsOperation>,
) -> Result<MutationStep<I, ReplaceIssueLabelsOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

#[derive(Serialize)]
struct SetStateRequest<'a> {
    state: &'a str,
    #[serde(skip_serializing_if = "str::is_empty")]
    state_reason: &'a str,
}

#[derive(Serialize)]
struct ReplaceLabelsRequest<'a> {
    labels: Vec<&'a str>,
}

pub(crate) fn issue_label_inputs(labels: &[String]) -> Result<Vec<&str>, RequestFailure> {
    if labels.len() > MAXIMUM_LABELS {
        return Err(defect());
    }
    let labels: Vec<_> = labels.iter().map(|label| label.trim()).collect();
    if labels.iter().any(|label| {
        label.is_empty() || label.chars().count() > 50 || label.chars().any(char::is_control)
    }) {
        return Err(defect());
    }
    Ok(labels)
}

fn invalid_answer() -> RequestFailure {
    RequestFailure::retry(FailureKind::Protocol, 0.0)
}

fn issue_web_url(endpoint: &str, issue_path: &str) -> Option<String> {
    let mut url = url::Url::parse(endpoint).ok()?;
    if url.host_str() == Some("api.github.com") && url.path().trim_matches('/').is_empty() {
        url.set_host(Some("github.com")).ok()?;
        url.set_port(None).ok()?;
    } else if url.path().trim_end_matches('/') != "/api/v3" {
        return None;
    }
    url.set_path(issue_path);
    Some(url.into())
}

#[cfg(test)]
mod tests {
    use super::issue_web_url;

    #[test]
    fn derives_web_urls_from_known_api_bases() {
        let path = "/octocat/hello-world/issues/42";
        assert_eq!(
            issue_web_url("https://api.github.com", path).as_deref(),
            Some("https://github.com/octocat/hello-world/issues/42")
        );
        assert_eq!(
            issue_web_url("https://git.example.com:9443/api/v3/", path).as_deref(),
            Some("https://git.example.com:9443/octocat/hello-world/issues/42")
        );
        assert_eq!(issue_web_url("http://127.0.0.1:12345", path), None);
    }
}
