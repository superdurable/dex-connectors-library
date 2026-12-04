// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Managed Enterprise WeChat instance to check.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetInstanceOnlineStatusInput {
    /// XingyAPI instance GUID.
    #[serde(rename = "instanceGUID")]
    pub instance_guid: String,
}
/// Login status and decimal account identifier.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetInstanceOnlineStatusOutput {
    /// True when a managed account is logged in.
    #[serde(rename = "isOnline")]
    pub is_online: bool,
    /// Decimal account identifier, empty when offline.
    #[serde(rename = "accountID")]
    pub account_id: String,
}
