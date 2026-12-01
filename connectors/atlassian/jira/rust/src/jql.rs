// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Typed clauses joined with AND to construct a bounded Jira search.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct IssueSearchFilter {
    /// Projects named by their Jira keys.
    pub project_keys: Vec<String>,
    /// Jira issue type names.
    pub issue_type_names: Vec<String>,
    /// Workflow status names.
    pub status_names: Vec<String>,
    /// Portable status category keys: new, indeterminate, or done.
    pub status_categories: Vec<String>,
    /// Atlassian account IDs of assignees.
    pub assignee_account_ids: Vec<String>,
    /// Include unassigned issues in the assignee condition.
    pub includes_unassigned: bool,
    /// Match at least one of these labels.
    pub labels: Vec<String>,
    /// Phrase as tokenized by Jira's text search.
    pub summary_phrase: String,
    /// Sort by createdDescending (default), updatedDescending, or createdAscending.
    pub order: String,
}

impl IssueSearchFilter {
    /// Build escaped JQL. Returns an error for an empty filter or an invalid clause.
    pub fn jql(&self) -> Result<String, &'static str> {
        let mut clauses = Vec::new();
        for (field, values) in [
            ("project", &self.project_keys),
            ("issuetype", &self.issue_type_names),
            ("status", &self.status_names),
            ("labels", &self.labels),
        ] {
            if let Some(clause) = in_clause(field, values)? {
                clauses.push(clause);
            }
        }
        if !self.status_categories.is_empty() {
            let ids = self
                .status_categories
                .iter()
                .map(|category| match category.as_str() {
                    "new" => Ok("2"),
                    "indeterminate" => Ok("4"),
                    "done" => Ok("3"),
                    _ => Err("Jira statusCategories accepts new, indeterminate, and done"),
                })
                .collect::<Result<Vec<_>, _>>()?;
            clauses.push(format!("statusCategory in ({})", ids.join(", ")));
        }
        if self.assignee_account_ids.iter().any(|id| {
            id.is_empty()
                || id.len() > 128
                || !id
                    .bytes()
                    .all(|byte| byte.is_ascii_alphanumeric() || b":_-".contains(&byte))
        }) {
            return Err("Jira assigneeAccountIds must be Atlassian account IDs");
        }
        match (
            in_clause("assignee", &self.assignee_account_ids)?,
            self.includes_unassigned,
        ) {
            (Some(clause), true) => clauses.push(format!("({clause} OR assignee is EMPTY)")),
            (Some(clause), false) => clauses.push(clause),
            (None, true) => clauses.push("assignee is EMPTY".into()),
            (None, false) => {}
        }
        if !self.summary_phrase.trim().is_empty() {
            clauses.push(summary_phrase_clause(self.summary_phrase.trim())?);
        }
        if clauses.is_empty() {
            return Err("Jira filters need at least one search clause");
        }
        let order = match self.order.as_str() {
            "" | "createdDescending" => "created DESC",
            "updatedDescending" => "updated DESC",
            "createdAscending" => "created ASC",
            _ => return Err("Jira filter order is invalid"),
        };
        Ok(format!("{} ORDER BY {order}", clauses.join(" AND ")))
    }
}

/// Quote one bounded value for caller-built JQL. Rejects control characters and values over 1024 characters.
pub fn quote_jql_string(value: &str) -> Result<String, &'static str> {
    if value.chars().count() > 1024
        || value
            .chars()
            .any(|character| character < ' ' || character == '\u{7f}')
    {
        return Err("Jira JQL values must contain at most 1024 characters and no ASCII controls");
    }
    Ok(escaped(value))
}

pub(crate) fn summary_phrase_clause(phrase: &str) -> Result<String, &'static str> {
    Ok(format!("summary ~ {}", quote_jql_string(&escaped(phrase))?))
}

fn escaped(value: &str) -> String {
    format!("\"{}\"", value.replace('\\', "\\\\").replace('"', "\\\""))
}

fn in_clause(field: &str, values: &[String]) -> Result<Option<String>, &'static str> {
    if values.is_empty() {
        return Ok(None);
    }
    if values.len() > 50 {
        return Err("Jira filter accepts at most 50 values per clause");
    }
    let quoted = values
        .iter()
        .map(|value| {
            let value = value.trim();
            if value.is_empty() {
                Err("Jira filter values cannot be blank")
            } else {
                quote_jql_string(value)
            }
        })
        .collect::<Result<Vec<_>, _>>()?;
    Ok(Some(format!("{field} in ({})", quoted.join(", "))))
}
