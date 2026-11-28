// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Page selection for the shop query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListShopsInput {
    /// One-based page index.
    pub page_index: i64,
    /// Requested shop count, 1–100.
    pub page_size: i64,
}

/// Shop metadata returned by Jushuitan.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Shop {
    /// ERP shop identifier.
    pub shop_id: i64,
    /// Shop display name.
    pub name: String,
    /// Platform name reported by Jushuitan.
    pub site: String,
}

/// Shop page returned by Jushuitan.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListShopsOutput {
    /// One-based page index.
    pub page_index: i64,
    /// Requested shop count, 1–100.
    pub page_size: i64,
    /// Whether another page is available.
    pub has_next: bool,
    /// Shops in provider order.
    pub shops: Vec<Shop>,
}
