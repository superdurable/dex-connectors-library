// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Issue, IssuePage, ListIssuesInput, generated_definitions,
    reads::{bounded, decode, is_login, null_as_default, require_provider, safe_url},
    repository_page::{
        AccountRecord, LabelRecord, MAXIMUM_LABEL_BYTES, MAXIMUM_LABELS, MAXIMUM_LOGIN_BYTES,
        MAXIMUM_TITLE_BYTES, bounded_names, defect, is_query_text, next_page, provider_time,
        repository, request_page, truncate_characters,
    },
    transport::RequestFailure,
};
use dex_connectors_sdk::{
    Call, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    Rfc3339NanoTimestamp, ValidationError,
};
use serde::Deserialize;
use std::sync::Arc;

impl Client {
    /// Bind the Query that reads one page of issues with the connection's OAuth method.
    pub fn list_issues(self: &Arc<Self>) -> ListIssuesOperation {
        ListIssuesOperation(self.clone())
    }
}

/// Read issues in provider order, excluding records for pull requests.
pub struct ListIssuesOperation(Arc<Client>);

impl Query for ListIssuesOperation {
    type Input = ListIssuesInput;
    type Output = IssuePage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListIssues::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.page(call, input) {
            Ok((page, receipt)) => QueryAttempt::branch("listed", page, receipt, None),
            Err(failure) => failure.attempt("listIssues"),
        }
    }
}

impl ListIssuesOperation {
    fn page(
        &self,
        call: &Call<'_>,
        input: &ListIssuesInput,
    ) -> Result<(IssuePage, Receipt), RequestFailure> {
        let (owner, name) = repository(&input.owner, &input.repository)?;
        let (size, page) = request_page(input.page_size, input.page, 30)?;
        let query = issue_query(input, size, page)?;
        let body_limit = if input.max_body_characters == 0 {
            4000
        } else {
            input.max_body_characters
        };
        if !(1..=16384).contains(&body_limit) {
            return Err(defect());
        }

        let mut keys = self.0.resolve(call)?;
        let response = self.0.get(
            call,
            &mut keys,
            &format!("/repos/{owner}/{name}/issues"),
            query,
        )?;
        let receipt = response.receipt();
        self.0.classify(&response, receipt.clone())?;
        response.issue_scopes(&keys.auth_method, receipt.clone())?;
        let rows: Vec<IssueRecord> = decode(&response.body, &receipt)?;
        if rows.len() > size as usize {
            return Err(RequestFailure::malformed(receipt));
        }
        let issues = rows
            .into_iter()
            .filter(|row| row.pull_request.is_none())
            .map(|row| row.output(body_limit as usize))
            .collect::<Option<Vec<_>>>()
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        let next_page = next_page(response.link_headers(), page)
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        Ok((IssuePage { issues, next_page }, receipt))
    }
}

/// Build a typed issue page Query Step.
pub fn new_list_issues_step<I>(
    config: QueryStepConfig<I, ListIssuesOperation>,
) -> Result<QueryStep<I, ListIssuesOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

fn issue_query(
    input: &ListIssuesInput,
    size: i64,
    page: i64,
) -> Result<Vec<(&'static str, String)>, RequestFailure> {
    let state = match input.state.trim() {
        "" | "open" => "open",
        state @ ("closed" | "all") => state,
        _ => return Err(defect()),
    };
    if input.labels.len() > MAXIMUM_LABELS {
        return Err(defect());
    }
    let labels: Vec<_> = input.labels.iter().map(|label| label.trim()).collect();
    if labels.iter().any(|label| {
        label.is_empty() || label.contains(',') || !is_query_text(label, MAXIMUM_LABEL_BYTES, true)
    }) {
        return Err(defect());
    }
    let mut query = vec![
        ("state", state.into()),
        ("sort", "created".into()),
        ("direction", "desc".into()),
        ("per_page", size.to_string()),
        ("page", page.to_string()),
    ];
    if !labels.is_empty() {
        query.push(("labels", labels.join(",")));
    }
    let creator = input.creator.trim();
    if !creator.is_empty() {
        if !is_login(creator) {
            return Err(defect());
        }
        query.push(("creator", creator.into()));
    }
    if let Some(time) = &input.updated_since {
        if time.is_zero() {
            return Err(defect());
        }
        query.push(("since", provider_time(time)));
    }
    Ok(query)
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct IssueRecord {
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) id: i64,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) node_id: String,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) number: i64,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) title: String,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) body: String,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) state: String,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) state_reason: String,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) html_url: String,
    pub(crate) user: Option<AccountRecord>,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) labels: Vec<LabelRecord>,
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) assignees: Vec<AccountRecord>,
    #[serde(deserialize_with = "null_as_default")]
    comments: i64,
    pub(crate) created_at: Option<Rfc3339NanoTimestamp>,
    pub(crate) updated_at: Option<Rfc3339NanoTimestamp>,
    closed_at: Option<Rfc3339NanoTimestamp>,
    pub(crate) pull_request: Option<PullRequestMarker>,
}

#[derive(Deserialize)]
pub(crate) struct PullRequestMarker {}

impl IssueRecord {
    fn output(self, body_limit: usize) -> Option<Issue> {
        let state = bounded(&self.state, 32);
        if self.number <= 0 || state.is_empty() || self.node_id.len() > 128 {
            return None;
        }
        let (body, body_truncated) = truncate_characters(self.body, body_limit);
        Some(Issue {
            number: self.number,
            node_id: self.node_id,
            title: bounded(&self.title, MAXIMUM_TITLE_BYTES),
            body,
            body_truncated,
            state,
            state_reason: bounded(&self.state_reason, 32),
            url: safe_url(&self.html_url),
            author_login: self.user.map_or_else(String::new, |user| {
                bounded(&user.login, MAXIMUM_LOGIN_BYTES)
            }),
            labels: bounded_names(
                self.labels.into_iter().map(|label| label.name),
                MAXIMUM_LABEL_BYTES,
            ),
            assignees: bounded_names(
                self.assignees.into_iter().map(|user| user.login),
                MAXIMUM_LOGIN_BYTES,
            ),
            comments: self.comments.max(0),
            created_at: self.created_at?.to_utc(),
            updated_at: self.updated_at?.to_utc(),
            closed_at: self.closed_at.map(|time| time.to_utc()),
        })
    }
}
