// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Empty input selects the SMS application in the project connection.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct GetSMSBalanceInput {}
/// Decimal credit counts preserve the precision and leading zeros supplied by SUBMAIL.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SMSBalance {
    /// General SMS credits.
    pub general_credits: String,
    /// Transactional SMS credits.
    pub transactional_credits: String,
}
