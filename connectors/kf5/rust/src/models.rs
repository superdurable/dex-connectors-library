// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// KF5 ticket lookup input.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetTicketInput {
    /// Provider ticket identifier.
    #[serde(rename = "ticketID")]
    pub ticket_id: i64,
}

/// KF5 ticket metadata returned by the provider.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetTicketOutput {
    /// Provider ticket identifier.
    #[serde(rename = "ticketID")]
    pub ticket_id: i64,
    /// Provider status.
    pub status: String,
    /// Provider priority.
    pub priority: String,
    /// Provider type.
    pub r#type: String,
    /// Provider created at.
    pub created_at: String,
    /// Provider updated at.
    pub updated_at: String,
}
