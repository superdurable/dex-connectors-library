// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Issue, IssueSearchFilter,
    client::{ReadError, Reply},
    generated_definitions::{GetIssue, SearchIssues},
    issue::{issue_id_or_key, requested_fields},
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::Arc;

/// Search one page of Jira issues using a filter or caller-built JQL.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchIssuesInput {
    /// Typed clauses escaped by the connector. Leave absent when using JQL.
    pub filter: Option<IssueSearchFilter>,
    /// Caller-built JQL. Quote interpolated values with `quote_jql_string`.
    pub jql: String,
    /// Up to 20 more Jira field IDs to return as JSON.
    pub additional_fields: Vec<String>,
    /// Page size from 1 to 100. Zero requests 50.
    pub page_size: i32,
    /// Opaque continuation token from a preceding page of the same search.
    pub next_page_token: String,
}

/// One matching issue page and its continuation.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct SearchIssuesOutput {
    /// Exact JQL sent to Jira.
    pub jql: String,
    /// Issues returned by this page.
    pub issues: Vec<Issue>,
    /// Continuation for the same filter. Empty on the last page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_page_token: String,
}

/// An issue key or ID and any Jira field IDs to return alongside standard fields.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct GetIssueInput {
    /// Key such as OPS-441 or a numeric issue ID.
    pub issue_id_or_key: String,
    /// Up to 20 more Jira field IDs to return as JSON.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub additional_fields: Vec<String>,
}

/// Reads Jira's enhanced issue search.
pub struct SearchIssuesOperation(Arc<Client>);

/// Reads the details and plain-text description of one Jira issue.
pub struct GetIssueOperation(Arc<Client>);

impl Client {
    /// Bind the enhanced search to this Jira connection.
    pub fn search_issues(self: &Arc<Self>) -> SearchIssuesOperation {
        SearchIssuesOperation(self.clone())
    }

    /// Bind the issue lookup to this Jira connection.
    pub fn get_issue(self: &Arc<Self>) -> GetIssueOperation {
        GetIssueOperation(self.clone())
    }
}

/// Build the search Query Step for an Atlassian connection.
pub fn new_search_issues_step<Input>(
    config: QueryStepConfig<Input, SearchIssuesOperation>,
) -> Result<QueryStep<Input, SearchIssuesOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build the issue lookup Query Step for an Atlassian connection.
pub fn new_get_issue_step<Input>(
    config: QueryStepConfig<Input, GetIssueOperation>,
) -> Result<QueryStep<Input, GetIssueOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

impl Query for SearchIssuesOperation {
    type Input = SearchIssuesInput;
    type Output = SearchIssuesOutput;

    fn definition(&self) -> QueryDefinition {
        SearchIssues::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        const OPERATION: &str = "searchIssues";
        let (jql, body) = match input.request() {
            Ok(request) => request,
            Err(message) => {
                return defect(message).attempt(
                    OPERATION,
                    Self::Output::default(),
                    Receipt::default(),
                );
            }
        };
        let mut session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(error) => {
                return error.attempt(OPERATION, Self::Output::default(), Receipt::default());
            }
        };
        let empty = SearchIssuesOutput {
            jql,
            ..SearchIssuesOutput::default()
        };
        let encoded = body.to_string();
        let reply = match self.0.read(
            call,
            &mut session,
            "POST",
            "/search/jql",
            Some(encoded.as_bytes()),
        ) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, empty, call_receipt(call)),
        };
        let receipt = receipt(call, &reply);
        match reply
            .document
            .and_then(|document| SearchPage::decode(document, &input.additional_fields))
        {
            Ok(page) => QueryAttempt::branch(
                "searched",
                SearchIssuesOutput {
                    issues: page.issues,
                    next_page_token: page.next_page_token,
                    ..empty
                },
                receipt,
                None,
            ),
            Err(error) => error.attempt(OPERATION, empty, receipt),
        }
    }
}

impl Query for GetIssueOperation {
    type Input = GetIssueInput;
    type Output = Issue;

    fn definition(&self) -> QueryDefinition {
        GetIssue::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        const OPERATION: &str = "getIssue";
        let Some(id) = issue_id_or_key(&input.issue_id_or_key) else {
            return defect("Jira issueIdOrKey must be an issue key or numeric ID").attempt(
                OPERATION,
                Issue::default(),
                Receipt::default(),
            );
        };
        let fields = match requested_fields(&input.additional_fields, true) {
            Ok(fields) => fields,
            Err(message) => {
                return defect(message).attempt(OPERATION, Issue::default(), Receipt::default());
            }
        };
        let mut session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(error) => return error.attempt(OPERATION, Issue::default(), Receipt::default()),
        };
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("fields", &fields.join(","))
            .finish();
        let path = format!("/issue/{id}?{query}");
        let reply = match self.0.read(call, &mut session, "GET", &path, None) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, Issue::default(), call_receipt(call)),
        };
        let mut receipt = receipt(call, &reply);
        receipt.provider_object_id = id.into();
        if reply.status == 404 {
            return ReadError::Branch(
                "notFound",
                FailureKind::NotFound,
                "Jira issue was not found",
            )
            .attempt(OPERATION, Issue::default(), receipt);
        }
        match reply.document.and_then(|body| {
            Issue::decode(body, &input.additional_fields, true).ok_or_else(ReadError::malformed)
        }) {
            Ok(issue) => {
                receipt.provider_object_id = issue.key.clone();
                QueryAttempt::branch("found", issue, receipt, None)
            }
            Err(error) => error.attempt(OPERATION, Issue::default(), receipt),
        }
    }
}

impl SearchIssuesInput {
    fn request(&self) -> Result<(String, Value), &'static str> {
        let jql = self.jql.trim();
        let jql = match (&self.filter, jql.is_empty()) {
            (Some(_), false) => return Err("Jira accepts one of filter and jql"),
            (Some(filter), true) => filter.jql()?,
            (None, _) if jql.is_empty() || jql.chars().count() > 16384 || jql.contains('\0') => {
                return Err("Jira jql must be nonblank and at most 16384 characters without NUL");
            }
            (None, _) => jql.into(),
        };
        let fields = requested_fields(&self.additional_fields, false)?;
        let size = match self.page_size {
            0 => 50,
            1..=100 => self.page_size,
            _ => return Err("Jira pageSize must be between 1 and 100"),
        };
        let token = self.next_page_token.trim();
        if token.len() > 4096 || !token.bytes().all(|byte| (0x20..=0x7e).contains(&byte)) {
            return Err("Jira nextPageToken must be a printable token from a previous search page");
        }
        let mut body = json!({ "jql": jql, "fields": fields, "maxResults": size });
        if !token.is_empty() {
            body["nextPageToken"] = token.into();
        }
        Ok((jql, body))
    }
}

struct SearchPage {
    issues: Vec<Issue>,
    next_page_token: String,
}

impl SearchPage {
    fn decode(document: Value, fields: &[String]) -> Result<Self, ReadError> {
        #[derive(Deserialize)]
        #[serde(rename_all = "camelCase")]
        struct Wire {
            issues: Option<Vec<Value>>,
            next_page_token: Option<String>,
        }
        let wire: Wire = serde_json::from_value(document).map_err(|_| ReadError::malformed())?;
        let token = wire.next_page_token.unwrap_or_default();
        if token.len() > 4096 {
            return Err(ReadError::malformed());
        }
        let issues = wire
            .issues
            .unwrap_or_default()
            .into_iter()
            .map(|issue| Issue::decode(issue, fields, false).ok_or_else(ReadError::malformed))
            .collect::<Result<Vec<_>, _>>()?;
        Ok(Self {
            issues,
            next_page_token: token,
        })
    }
}

pub(crate) fn check_provider(provider: &str) -> Result<(), ValidationError> {
    if provider != "atlassian" {
        return Err(ValidationError::new("Jira connection provider differs"));
    }
    Ok(())
}

fn defect(message: &'static str) -> ReadError {
    ReadError::Branch("defect", FailureKind::Validation, message)
}

pub(crate) fn call_receipt(call: &Call<'_>) -> Receipt {
    Receipt {
        call_id: call.id.clone(),
        idempotency_key: call.idempotency_key.clone(),
        provider: "jira".into(),
        observed_at: Rfc3339NanoTimestamp::now_utc(),
        ..Receipt::default()
    }
}

fn receipt(call: &Call<'_>, reply: &Reply) -> Receipt {
    Receipt {
        provider_request_id: reply.receipt().provider_request_id,
        ..call_receipt(call)
    }
}
