// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// ListProjectsInput selects a one-based page and number of projects per page.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListProjectsInput {
    /// Page defaults to 1 when omitted; valid values are positive.
    pub page: i64,
    /// PageSize defaults to 10 when omitted; valid values are 1 through 100.
    pub page_size: i64,
}

/// ProjectInfo is one TiDB Cloud project accessible to the API key.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProjectInfo {
    /// ID is the stable project identifier.
    pub id: String,
    /// OrgID is the owning organization identifier.
    pub org_id: String,
    /// Name is the project display name.
    pub name: String,
    /// ClusterCount is the number of clusters in the project.
    pub cluster_count: i64,
    /// UserCount is the number of project users.
    pub user_count: i64,
    /// CreateTimestamp is the provider timestamp string.
    pub create_timestamp: String,
    /// Type is the provider project type when supplied.
    #[serde(rename = "type", skip_serializing_if = "String::is_empty")]
    pub project_type: String,
}

/// ListProjectsOutput contains one page and the provider's total count.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListProjectsOutput {
    /// Items contains this page's projects.
    pub items: Vec<ProjectInfo>,
    /// Total is the total number of accessible projects.
    pub total: i64,
    /// Page is the requested one-based page.
    pub page: i64,
    /// PageSize is the requested maximum number of projects.
    pub page_size: i64,
}
