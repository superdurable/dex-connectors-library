// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::adf;
use chrono::DateTime;
use dex_connectors_sdk::Rfc3339NanoTimestamp;
use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::LazyLock,
};

pub(crate) static NUMERIC_ID: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[1-9][0-9]{0,17}$").unwrap());
pub(crate) static ISSUE_KEY: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Za-z][A-Za-z0-9_]*-[1-9][0-9]{0,17}$").unwrap());
pub(crate) static FIELD_ID: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$").unwrap());
pub(crate) static PROJECT_KEY: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Z][A-Z0-9_]{0,254}$").unwrap());
pub(crate) static ACCOUNT_ID: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[A-Za-z0-9:_-]{1,128}$").unwrap());
pub(crate) const STANDARD_FIELDS: &[&str] = &[
    "summary",
    "status",
    "issuetype",
    "project",
    "assignee",
    "reporter",
    "priority",
    "labels",
    "created",
    "updated",
];

/// A Jira issue and its requested fields.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Issue {
    /// Stable numeric issue ID.
    pub id: String,
    /// Current issue key, which can change after a move.
    pub key: String,
    /// One-line title.
    pub summary: String,
    /// Site workflow status.
    pub status: IssueStatus,
    /// Jira issue type.
    pub issue_type: IssueTypeReference,
    /// Project containing the issue.
    pub project: ProjectReference,
    /// Assigned account, when visible.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub assignee: Option<AccountReference>,
    /// Reporting account, when visible.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub reporter: Option<AccountReference>,
    /// Issue priority, when used by the project.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub priority: Option<PriorityReference>,
    /// Labels attached to the issue.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<String>,
    /// Plain-text description returned by getIssue.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// True when the description exceeded 32767 characters.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub is_description_truncated: bool,
    /// Creation time in UTC.
    pub created_at: Rfc3339NanoTimestamp,
    /// Last update time in UTC.
    pub updated_at: Rfc3339NanoTimestamp,
    /// Raw values for the explicitly requested additional field IDs.
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub additional_fields: BTreeMap<String, Value>,
}

/// A status in the issue's workflow.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct IssueStatus {
    /// Stable status ID.
    pub id: String,
    /// Site workflow status name.
    pub name: String,
    /// Portable category key, when reported by Jira.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub category_key: String,
}

/// An issue's type.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct IssueTypeReference {
    /// Stable issue type ID.
    pub id: String,
    /// Site issue type name.
    pub name: String,
    /// Whether the issue type denotes a subtask.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub is_subtask: bool,
}

/// A Jira project.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ProjectReference {
    /// Numeric project ID.
    pub id: String,
    /// Project key.
    pub key: String,
    /// Project display name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// An Atlassian account exposed by Jira.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AccountReference {
    /// Atlassian account ID.
    pub account_id: String,
    /// Public account display name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub display_name: String,
}

/// A priority as defined by the Jira site.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct PriorityReference {
    /// Priority ID.
    pub id: String,
    /// Priority name.
    pub name: String,
}

impl Issue {
    pub(crate) fn decode(
        value: Value,
        additional_fields: &[String],
        includes_description: bool,
    ) -> Option<Self> {
        let resource: IssueResource = serde_json::from_value(value).ok()?;
        if !NUMERIC_ID.is_match(&resource.id) || !ISSUE_KEY.is_match(&resource.key) {
            return None;
        }
        let raw = resource.fields.unwrap_or_default();
        let fields = if raw.is_null() {
            WireFields::default()
        } else if raw.is_object() {
            WireFields::deserialize(&raw).ok()?
        } else {
            return None;
        };
        let (description, is_description_truncated) = if includes_description {
            adf::plain_text(raw.get("description").cloned())?
        } else {
            (String::new(), false)
        };
        Some(Self {
            id: resource.id,
            key: resource.key,
            summary: fields.summary.unwrap_or_default(),
            status: fields.status.map(IssueStatus::from).unwrap_or_default(),
            issue_type: fields
                .issue_type
                .map(|kind| IssueTypeReference {
                    id: kind.id,
                    name: kind.name,
                    is_subtask: kind.subtask,
                })
                .unwrap_or_default(),
            project: fields.project.unwrap_or_default(),
            assignee: fields
                .assignee
                .filter(|account| !account.account_id.is_empty()),
            reporter: fields
                .reporter
                .filter(|account| !account.account_id.is_empty()),
            priority: fields.priority,
            labels: fields.labels.unwrap_or_default(),
            description,
            is_description_truncated,
            created_at: jira_time(fields.created.as_deref())?,
            updated_at: jira_time(fields.updated.as_deref())?,
            additional_fields: additional_fields
                .iter()
                .filter_map(|field| Some((field.clone(), raw.get(field)?.clone())))
                .collect(),
        })
    }
}

#[derive(Deserialize)]
struct IssueResource {
    id: String,
    key: String,
    fields: Option<Value>,
}

#[derive(Default, Deserialize)]
struct WireFields {
    summary: Option<String>,
    status: Option<WireStatus>,
    #[serde(rename = "issuetype")]
    issue_type: Option<WireIssueType>,
    project: Option<ProjectReference>,
    assignee: Option<AccountReference>,
    reporter: Option<AccountReference>,
    priority: Option<PriorityReference>,
    labels: Option<Vec<String>>,
    created: Option<String>,
    updated: Option<String>,
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(crate) struct WireStatus {
    id: String,
    name: String,
    status_category: Option<WireCategory>,
}

impl From<WireStatus> for IssueStatus {
    fn from(wire: WireStatus) -> Self {
        Self {
            id: wire.id,
            name: wire.name,
            category_key: wire
                .status_category
                .map_or_else(String::new, |category| category.key),
        }
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct WireIssueType {
    id: String,
    name: String,
    subtask: bool,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct WireCategory {
    key: String,
}

pub(crate) fn issue_id_or_key(text: &str) -> Option<&str> {
    let text = text.trim();
    (ISSUE_KEY.is_match(text) || NUMERIC_ID.is_match(text)).then_some(text)
}

pub(crate) fn requested_fields(
    additional: &[String],
    includes_description: bool,
) -> Result<Vec<&str>, &'static str> {
    if additional.len() > 20 || additional.iter().any(|field| !FIELD_ID.is_match(field)) {
        return Err("Jira additionalFields must contain at most 20 valid field IDs");
    }
    let mut requested = STANDARD_FIELDS.to_vec();
    if includes_description {
        requested.push("description");
    }
    let mut seen: BTreeSet<_> = requested.iter().copied().collect();
    requested.extend(
        additional
            .iter()
            .map(String::as_str)
            .filter(|field| seen.insert(*field)),
    );
    Ok(requested)
}

pub(crate) fn jira_time(value: Option<&str>) -> Option<Rfc3339NanoTimestamp> {
    let value = value.unwrap_or_default();
    if value.is_empty() {
        return Some(Rfc3339NanoTimestamp::default());
    }
    let time = DateTime::parse_from_rfc3339(value)
        .or_else(|_| DateTime::parse_from_str(value, "%Y-%m-%dT%H:%M:%S%.f%z"))
        .ok()?;
    Rfc3339NanoTimestamp::from_wire(
        &time
            .with_timezone(&chrono::Utc)
            .to_rfc3339_opts(chrono::SecondsFormat::AutoSi, true),
    )
    .ok()
}
