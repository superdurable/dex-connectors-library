// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a single Chinese exchange trading date.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetTradingDayInput {
    /// Exchange identifier, SSE, SZSE, or BSE.
    pub exchange: String,
    /// Gregorian date in YYYYMMDD format.
    pub date: String,
}

/// Trading status for the requested exchange and date.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTradingDayOutput {
    /// Exchange identifier.
    pub exchange: String,
    /// Requested date in YYYYMMDD format.
    pub date: String,
    /// Whether trading opened on the requested date.
    pub is_open: bool,
    /// Previous trading date, or an empty string when unavailable.
    pub previous_trading_date: String,
}
