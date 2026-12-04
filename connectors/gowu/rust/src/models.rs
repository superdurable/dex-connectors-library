// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Query the application bound to the configured connection.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct GetAccessClientInput {}

/// Application metadata returned by Gowu.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(rename_all = "camelCase")]
pub struct AccessClientResult {
    /// Application description, or an empty string when absent.
    pub remark: String,
    /// Cumulative provider-reported API call count.
    pub api_call_count: i64,
}
