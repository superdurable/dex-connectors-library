// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a delivery order for a status query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryOrderStatusInput {
    /// Delivery activity ID used when creating the order.
    pub delivery_id: i64,
    /// Order ID issued by Meituan Delivery.
    pub meituan_order_id: String,
}

/// Order identifiers and current delivery status without rider information.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct OrderStatusResult {
    /// Delivery activity ID used when creating the order.
    pub delivery_id: i64,
    /// Order ID issued by Meituan Delivery.
    pub meituan_order_id: String,
    /// Merchant order ID confirmed by the provider.
    pub merchant_order_id: String,
    /// Delivery state code returned by Meituan.
    pub status: i64,
    /// Unix timestamp of the most recent status change, in seconds.
    pub operated_at: i64,
}
