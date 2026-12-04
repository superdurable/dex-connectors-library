// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a Feihan recharge order by its merchant identifier.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct QueryRechargeOrderInput {
    /// Merchant order ID supplied when the recharge was created.
    #[serde(rename = "merchantOrderId")]
    pub merchant_order_id: String,
}

/// Recharge status returned by Feihan.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RechargeOrderResult {
    /// Order identifier confirmed by Feihan.
    #[serde(rename = "merchantOrderId")]
    pub merchant_order_id: String,
    /// Current provider recharge state code.
    pub recharge_status: i64,
}
