// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Input for the daily push quota query.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPushQuotaInput {}
/// Provider-reported daily push quota.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPushQuotaOutput {
    /// Total daily push quota.
    pub total_count: i64,
    /// Push quota consumed.
    pub push_count: i64,
    /// Push quota remaining.
    pub remain_count: i64,
}
