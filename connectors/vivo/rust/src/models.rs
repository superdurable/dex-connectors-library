// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Input for the published app version query.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetOnlineVersionInput {
    /// Android application package name.
    pub package_name: String,
}
/// Provider-reported published app version.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetOnlineVersionOutput {
    /// Requested Android application package name.
    pub package_name: String,
    /// Published version label.
    pub version_name: String,
    /// Published version number.
    pub version_code: i64,
}
