// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Input for the storage usage query.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetServiceUsageInput {}
/// Provider-reported storage usage.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetServiceUsageOutput {
    /// Nonnegative number of stored bytes.
    pub bytes: i64,
}
