// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Empty input. The connection identifies the Baima account.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
pub struct GetWaybillBalanceInput {}
/// Remaining ordinary Baima waybills.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetWaybillBalanceOutput {
    /// Remaining free waybills.
    pub free_count: i64,
    /// Remaining paid waybills.
    pub paid_count: i64,
}
