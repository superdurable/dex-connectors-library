// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a completed China Standard Time reporting day.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetBehaviorSummaryInput {
    /// Reporting date in YYYY-MM-DD format.
    pub date: String,
}

/// Daily aggregate activity counts for the mini app.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetBehaviorSummaryOutput {
    /// Active users.
    pub active_user_count: i64,
    /// New users.
    pub new_user_count: i64,
    /// Reported total users.
    pub total_user_count: i64,
    /// Mini app opens.
    pub open_count: i64,
    /// Shares.
    pub share_count: i64,
}
