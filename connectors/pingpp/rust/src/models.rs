// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select Ping++ charge status for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetChargeStatusInput {
    /// Charge identifier beginning with ch_.
    pub charge_id: String,
}

/// Public Ping++ charge status returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetChargeStatusOutput {
    /// Identifier of the requested charge.
    pub charge_id: String,
    /// Whether the charge has been paid.
    pub paid: bool,
    /// Whether the charge has been refunded.
    pub refunded: bool,
    /// Whether the charge has been reversed.
    pub reversed: bool,
    /// Whether the charge was created in live mode.
    pub live_mode: bool,
}
