// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Select all rooms available to the configured API user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct ListRoomsInput {}

/// Rooms accessible to the administrator returned by the token exchange.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
pub struct ListRoomsOutput {
    /// Rooms in the order returned by Quanshi.
    pub rooms: Vec<RoomSummary>,
}

/// Public metadata for one room accessible to the Quanshi API user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(rename_all = "camelCase")]
pub struct RoomSummary {
    /// Stable provider room identifier.
    pub id: i64,
    /// Meeting room name.
    pub name: String,
    /// Number of people the room supports.
    pub capacity: i64,
    /// Provider roomStatus value.
    pub status: i64,
}
