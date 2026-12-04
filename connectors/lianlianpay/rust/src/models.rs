// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Merchant order to query using the selected connection.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryPaymentStatusInput {
    /// Merchant order number of up to 32 printable non-space ASCII characters.
    pub merchant_order_id: String,
}
/// Processing status for the requested merchant order.
#[derive(Default, Clone, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PaymentStatusResult {
    /// Merchant order number.
    pub merchant_order_id: String,
    /// Provider processing status.
    pub status: String,
}
