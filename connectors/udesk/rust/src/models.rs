// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select all ticket statuses or filter on the provider's enabled flag.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListTicketStatusesInput {
    /// Omit to list every status, or supply true or false to select that state.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub enabled_only: Option<bool>,
}

/// Ticket statuses in provider order, including an empty list when no statuses match.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct ListTicketStatusesOutput {
    /// Account-defined statuses returned by Udesk.
    pub statuses: Vec<TicketStatus>,
}

/// Public fields of an account-defined ticket status.
#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct TicketStatus {
    /// Stable Udesk status identifier.
    pub status_id: i64,
    /// Account-configured Chinese name.
    pub name: String,
    /// Provider-generated English name.
    pub english_name: String,
    /// Whether the status is available to users.
    pub enabled: bool,
    /// Provider color, empty when unassigned.
    pub color: String,
}
