// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// ListInstancesInput selects a one-based page and number of instances per page.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListInstancesInput {
    /// PageNumber defaults to 1 when omitted; valid values are positive.
    pub page_number: i64,
    /// PageSize defaults to 10 when omitted; valid values are 1 through 100.
    pub page_size: i64,
}

/// InstanceInfo contains selected non-secret cluster fields.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InstanceInfo {
    /// ID is the provider's cluster ID.
    pub id: String,
    /// Name is the cluster display name.
    pub name: String,
    /// State is the provider's cluster state.
    pub state: String,
    /// Region is the cluster deployment region.
    pub region: String,
}

/// ListInstancesOutput contains one page and the provider's total count.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListInstancesOutput {
    /// Items contains this page's instances.
    pub items: Vec<InstanceInfo>,
    /// Total is the total number of accessible instances in the project.
    pub total: i64,
    /// PageNumber is the requested one-based page.
    pub page_number: i64,
    /// PageSize is the requested maximum number of instances.
    pub page_size: i64,
}
