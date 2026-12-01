// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client,
    adf::document_from_text,
    fenced_write::{
        CALL_PROPERTY, FencedMutation, ReadBack, ReadBackRetry, decode, invoke_fenced,
        validation_defect,
    },
    generated_definitions::CreateIssue,
    issue::{ISSUE_KEY, NUMERIC_ID},
    jql::{quote_jql_string, summary_phrase_clause},
    queries::check_provider,
};
use dex_connectors_sdk::{
    Call, CallId, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition, MutationStep,
    MutationStepConfig, Receipt, ValidationError,
};
use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::{Arc, LazyLock};

static PROJECT_KEY: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Z][A-Z0-9_]{0,254}$").unwrap());
static ACCOUNT_ID: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Za-z0-9:_-]{1,128}$").unwrap());

/// The fields for one issue. Supply a project by key or ID and an issue type by name or ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateIssueInput {
    /// Uppercase Jira project key such as OPS. Leave blank when supplying a project ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_key: String,
    /// Numeric project ID. Leave blank when supplying a project key.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_id: String,
    /// Project issue type name such as Task or Bug. Leave blank when supplying an issue type ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub issue_type_name: String,
    /// Numeric issue type ID. Leave blank when supplying an issue type name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub issue_type_id: String,
    /// A one-line issue title of up to 255 characters.
    pub summary: String,
    /// Optional plain-text description up to 32767 characters. Blank lines split paragraphs.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Up to 50 labels with no whitespace, such as `customer-reported`.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<String>,
    /// Atlassian account ID for the assignee. Blank leaves the project default in effect.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub assignee_account_id: String,
}

/// A created Jira issue or the requested project and summary when the issue could not be confirmed.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateIssueOutput {
    /// The new issue's numeric ID. Empty when Jira's write was not confirmed.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub issue_id: String,
    /// The new issue's key such as OPS-442. Empty when Jira's write was not confirmed.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub issue_key: String,
    /// The requested Jira project key, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_key: String,
    /// The requested Jira project ID, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_id: String,
    /// The requested issue title.
    pub summary: String,
    /// Sorted field IDs Jira identified when refusing the issue.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub rejected_field_ids: Vec<String>,
}

/// A fenced Jira issue creation Mutation. Uses the Call ID property to reconcile retries.
pub struct CreateIssueOperation(Arc<Client>);

impl Client {
    /// Bind the createIssue Mutation to this Jira connection.
    pub fn create_issue(self: &Arc<Self>) -> CreateIssueOperation {
        CreateIssueOperation(self.clone())
    }
}

/// Bind createIssue to a Dex Step with an Atlassian connection.
pub fn new_create_issue_step<Input>(
    config: MutationStepConfig<Input, CreateIssueOperation>,
) -> Result<MutationStep<Input, CreateIssueOperation>, ValidationError> {
    check_provider(&config.connection.provider)?;
    MutationStep::new(config)
}

impl Mutation for CreateIssueOperation {
    type Input = CreateIssueInput;
    type Output = CreateIssueOutput;

    fn definition(&self) -> MutationDefinition {
        CreateIssue::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let output = CreateIssueOutput {
            project_id: input.project_id.trim().into(),
            project_key: input.project_key.trim().into(),
            summary: input.summary.trim().into(),
            ..Default::default()
        };
        match input.request_fields(&output) {
            Ok(fields) => invoke_fenced(
                &self.0,
                call,
                self.definition().step_defaults.execute_method_timeout,
                output,
                json!({"fields": fields}),
            ),
            Err(message) => validation_defect(output, message),
        }
    }
}

impl CreateIssueInput {
    fn request_fields(&self, output: &CreateIssueOutput) -> Result<Value, String> {
        let project = match (output.project_key.as_str(), output.project_id.as_str()) {
            (key, "") if PROJECT_KEY.is_match(key) => json!({"key": key}),
            ("", id) if NUMERIC_ID.is_match(id) => json!({"id": id}),
            ("", "") => return Err("Set exactly one of projectKey and projectId".into()),
            (_, "") => return Err("projectKey must be an uppercase project key such as OPS".into()),
            ("", _) => return Err("projectId must be a numeric project ID".into()),
            _ => return Err("Set exactly one of projectKey and projectId".into()),
        };
        let issue_type = match (self.issue_type_name.trim(), self.issue_type_id.trim()) {
            ("", "") => return Err("Set exactly one of issueTypeName and issueTypeId".into()),
            (name, "") => {
                validate_single_line(name, "issueTypeName")?;
                json!({"name": name})
            }
            ("", id) if NUMERIC_ID.is_match(id) => json!({"id": id}),
            ("", _) => return Err("issueTypeId must be a numeric issue type ID".into()),
            _ => return Err("Set exactly one of issueTypeName and issueTypeId".into()),
        };
        validate_single_line(&output.summary, "summary")?;
        let mut fields =
            json!({"project": project, "issuetype": issue_type, "summary": output.summary});
        let description = document_from_text(&self.description, "description", false)?;
        if !self.description.trim().is_empty() {
            fields["description"] = description;
        }
        validate_labels(&self.labels)?;
        if !self.labels.is_empty() {
            fields["labels"] = json!(self.labels);
        }
        let assignee = self.assignee_account_id.trim();
        if !assignee.is_empty() {
            if !ACCOUNT_ID.is_match(assignee) {
                return Err("assigneeAccountId must be an Atlassian account ID".into());
            }
            fields["assignee"] = json!({"accountId": assignee});
        }
        Ok(fields)
    }
}

impl FencedMutation for CreateIssueOutput {
    type Resource = CreatedIssue;
    const OPERATION: &str = "createIssue";
    const SUBJECT: &str = "issue";
    const NOT_FOUND_BRANCH: &str = "providerRejected";

    fn write_path(&self) -> String {
        "/issue".to_owned()
    }

    fn provider_id(issue: &CreatedIssue) -> &str {
        issue.id()
    }

    fn can_complete(issue: &CreatedIssue) -> bool {
        ISSUE_KEY.is_match(issue.key())
    }

    fn rejected_field_ids(&mut self) -> &mut Vec<String> {
        &mut self.rejected_field_ids
    }

    fn find(
        &self,
        read_back: &mut ReadBack<'_, '_>,
        provider_id: &str,
    ) -> Result<Option<CreatedIssue>, ReadBackRetry> {
        if !provider_id.is_empty() {
            if !NUMERIC_ID.is_match(provider_id) {
                return Ok(None);
            }
            let path = format!("/issue/{provider_id}?fields=summary&properties={CALL_PROPERTY}");
            let candidate = decode::<IssueCandidate>(read_back.read("GET", &path, None)?)
                .filter(|candidate| candidate.issue.id() == provider_id && self.matches(candidate));
            return match candidate {
                Some(candidate) if candidate.confirms(read_back)? => Ok(Some(candidate.issue)),
                _ => Ok(None),
            };
        }
        let project = if self.project_id.is_empty() {
            let Ok(quoted) = quote_jql_string(&self.project_key) else {
                return Ok(None);
            };
            quoted
        } else {
            self.project_id.clone()
        };
        let Ok(summary) = summary_phrase_clause(&self.summary) else {
            return Ok(None);
        };
        let body = json!({
            "jql": format!("project = {project} AND {summary} ORDER BY created DESC"),
            "fields": ["summary"], "properties": [CALL_PROPERTY], "maxResults": 50,
        })
        .to_string();
        let Some(page) =
            decode::<IssuePage>(read_back.read("POST", "/search/jql", Some(body.as_bytes()))?)
        else {
            return Ok(None);
        };
        for candidate in page.issues.unwrap_or_default() {
            if self.matches(&candidate) && candidate.confirms(read_back)? {
                return Ok(Some(candidate.issue));
            }
        }
        Ok(None)
    }

    fn complete(mut self, issue: CreatedIssue, mut receipt: Receipt) -> MutationAttempt<Self> {
        self.issue_id = issue.id.unwrap_or_default();
        self.issue_key = issue.key.unwrap_or_default();
        receipt.provider_object_id = self.issue_key.clone();
        MutationAttempt::branch("created", self, receipt, None)
    }
}

impl CreateIssueOutput {
    fn matches(&self, candidate: &IssueCandidate) -> bool {
        NUMERIC_ID.is_match(candidate.issue.id())
            && ISSUE_KEY.is_match(candidate.issue.key())
            && candidate
                .fields
                .as_ref()
                .and_then(|fields| fields.summary.as_deref())
                == Some(self.summary.as_str())
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct CreatedIssue {
    id: Option<String>,
    key: Option<String>,
}

impl CreatedIssue {
    fn id(&self) -> &str {
        self.id.as_deref().unwrap_or_default()
    }

    fn key(&self) -> &str {
        self.key.as_deref().unwrap_or_default()
    }
}

#[derive(Deserialize)]
struct IssuePage {
    issues: Option<Vec<IssueCandidate>>,
}

#[derive(Deserialize)]
struct IssueCandidate {
    #[serde(flatten)]
    issue: CreatedIssue,
    fields: Option<IssueFields>,
    properties: Option<std::collections::BTreeMap<String, Value>>,
}

#[derive(Deserialize)]
struct IssueFields {
    summary: Option<String>,
}

impl IssueCandidate {
    fn confirms(&self, read_back: &mut ReadBack<'_, '_>) -> Result<bool, ReadBackRetry> {
        if let Some(property) = self
            .properties
            .as_ref()
            .and_then(|properties| properties.get(CALL_PROPERTY))
        {
            let value = property.as_str().or_else(|| property["value"].as_str());
            return Ok(value.is_some_and(|value| read_back.matches(value)));
        }
        let path = format!("/issue/{}/properties/{CALL_PROPERTY}", self.issue.id());
        read_back.has_property(&path)
    }
}

fn validate_single_line(text: &str, field: &str) -> Result<(), String> {
    if text.is_empty() {
        return Err(format!("{field} is required"));
    }
    if text.chars().count() > 255 {
        return Err(format!("{field} cannot exceed 255 characters"));
    }
    if text
        .chars()
        .any(|character| character < ' ' || character == '\u{7f}')
    {
        return Err(format!(
            "{field} must be one line without control characters"
        ));
    }
    Ok(())
}

fn validate_labels(labels: &[String]) -> Result<(), &'static str> {
    if labels.len() > 50 {
        return Err("labels accepts at most 50 labels");
    }
    if labels.iter().any(|label| {
        label.is_empty()
            || label.chars().count() > 255
            || label.chars().any(|character| {
                character <= ' '
                    || matches!(
                        character,
                        '\u{7f}' | '\u{85}' | '\u{a0}' | '\u{2028}' | '\u{2029}'
                    )
            })
    }) {
        return Err("each label must be 1 to 255 characters without whitespace");
    }
    Ok(())
}
