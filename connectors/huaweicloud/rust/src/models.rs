// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Select all projects available to the configured API user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct ListAccessibleProjectsInput {}

/// Projects accessible to the connected IAM user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct ListAccessibleProjectsOutput {
    /// Projects in the order returned by HuaweiCloud.
    pub projects: Vec<AccessibleProject>,
}

/// Public metadata for one project accessible to the Huawei Cloud IAM user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(rename_all = "camelCase")]
pub struct AccessibleProject {
    /// Stable IAM project identifier.
    pub id: String,
    /// Project display name.
    pub name: String,
    /// Whether IAM reports the project as enabled.
    pub enabled: bool,
    /// Identifier of the project owner’s domain.
    pub domain_id: String,
}
