// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Select all organizations available to the configured API user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct ListOrganizationsInput {}

/// Organizations accessible to the application's default user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct ListOrganizationsOutput {
    /// Organizations in the order returned by Suxin.
    pub organizations: Vec<OrganizationSummary>,
}

/// Public metadata for one organization accessible to the Suxin API user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(rename_all = "camelCase")]
pub struct OrganizationSummary {
    /// Provider-assigned numeric identifier, preserved as text.
    pub id: String,
    /// Organization display name.
    pub name: String,
    /// Company or self-employed entity classification.
    pub entity_type: String,
    /// Provider verification status.
    pub certify_status: String,
}
