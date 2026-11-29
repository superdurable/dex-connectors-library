// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Existing IM user to inspect.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct CheckUserOnlineInput {
    /// RongCloud IM user identifier.
    #[serde(rename = "userId")]
    pub user_id: String,
}
/// Current IM presence reported by RongCloud.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct CheckUserOnlineOutput {
    /// True when the user is online.
    #[serde(rename = "isOnline")]
    pub is_online: bool,
}
