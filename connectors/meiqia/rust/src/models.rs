// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Meiqia conversation lookup input.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetConversationInput {
    /// Provider conversation identifier.
    #[serde(rename = "conversationID")]
    pub conversation_id: i64,
}

/// Meiqia conversation metadata returned by the provider.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetConversationOutput {
    /// Provider conversation identifier.
    #[serde(rename = "conversationID")]
    pub conversation_id: i64,
    /// Provider started at.
    pub started_at: String,
    /// Provider ended at.
    pub ended_at: String,
    /// Provider main channel.
    pub main_channel: String,
}
