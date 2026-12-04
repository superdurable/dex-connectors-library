// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a Dada delivery order by its merchant identifier.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct QueryOrderStatusInput {
    /// Merchant order ID supplied when the delivery was created.
    #[serde(rename = "orderID")]
    pub order_id: String,
}

/// Delivery status returned by Dada without rider information.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct OrderStatus {
    /// Order identifier confirmed by Dada.
    #[serde(rename = "orderID")]
    pub order_id: String,
    /// Current provider delivery state code.
    pub status_code: i64,
    /// Human-readable label for the delivery state.
    pub status_message: String,
}
