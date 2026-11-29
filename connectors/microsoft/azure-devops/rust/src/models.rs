// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Query input for Azure DevOps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetWorkItemInput {
    /// Decimal work item ID.
    pub work_item_id: String,
}

/// Provider result for Azure DevOps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct WorkItemMetadata {
    /// Work item identifier.
    pub id: i64,
    /// Work item title.
    pub title: String,
    /// Workflow state.
    pub state: String,
    /// Work item type.
    pub work_item_type: String,
}

/// Query input for Azure DevOps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListProjectsInput {
    /// Maximum number of projects, from 1 to 100.
    pub top: i64,
    /// Nonnegative page offset. Defaults to zero.
    #[serde(default)]
    pub skip: i64,
}

/// Provider result for Azure DevOps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Projects {
    /// Projects in provider order.
    pub projects: Vec<ProjectMetadata>,
    /// Requested page size.
    pub top: i64,
    /// Requested offset.
    #[serde(default)]
    pub skip: i64,
}

/// Provider result for Azure DevOps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ProjectMetadata {
    /// Project identifier.
    pub id: String,
    /// Project name.
    pub name: String,
    /// Project state.
    pub state: String,
}

/// Query input for Azure DevOps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct QueryWorkItemsInput {
    /// Project name or ID.
    pub project: String,
    /// Read-only WIQL SELECT query.
    pub wiql: String,
    /// Maximum number of results, from 1 to 200.
    pub top: i64,
}

/// Provider result for Azure DevOps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct WorkItemIDs {
    /// Matching work item IDs in provider order.
    pub ids: Vec<i64>,
}
