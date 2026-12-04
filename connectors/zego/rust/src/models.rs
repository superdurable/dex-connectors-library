// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Existing ZIM room to inspect.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetRoomUserCountInput {
    /// Zego ZIM room identifier.
    #[serde(rename = "roomId")]
    pub room_id: String,
}
/// Current ZIM room member count reported by Zego.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetRoomUserCountOutput {
    /// Number of current room members.
    pub count: i64,
}
