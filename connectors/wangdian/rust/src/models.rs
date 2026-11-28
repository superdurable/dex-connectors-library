// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Page selection for the shop query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListShopsInput {
    /// Zero-based page number, at most one million.
    pub page: i64,
    /// Requested shop count, 1–100. Zero selects 30.
    pub page_size: i64,
}

/// Shop metadata returned by Wangdian.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ShopSummary {
    /// Exact decimal provider shop ID, including leading zeros.
    pub id: String,
    /// Shop code assigned by the ERP.
    pub number: String,
    /// Shop display name.
    pub name: String,
    /// Platform identifier.
    #[serde(rename = "platformID")]
    pub platform_id: i64,
    /// Provider authorization state from zero through three.
    pub authorization_state: i64,
}

/// Shop page returned by Wangdian.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListShopsOutput {
    /// Total number of enabled shops.
    pub total: i64,
    /// Next zero-based page, or zero at the end.
    pub next_page: i64,
    /// Shops in provider order.
    pub shops: Vec<ShopSummary>,
}
