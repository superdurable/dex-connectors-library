// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Input for the owned app ID query.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LookupAppIDInput {
    /// Android application package name.
    pub package_name: String,
}
/// Provider-reported owned app ID.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct LookupAppIDOutput {
    /// Requested Android application package name.
    pub package_name: String,
    /// Positive ID of the owned app, or zero for an unmatched package.
    #[serde(rename = "appID")]
    pub app_id: i64,
}
