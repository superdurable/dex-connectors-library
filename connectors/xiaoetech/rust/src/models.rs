// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Empty input. The connection identifies the authorized store.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
pub struct ListRootGoodsCategoriesInput {}
/// A root goods category with its public display metadata.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GoodsCategory {
    /// Provider category identifier.
    pub id: i64,
    /// Category display title.
    pub title: String,
    /// Whether the category has child categories.
    pub has_children: bool,
}
/// The store's root goods categories in provider order.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
pub struct ListRootGoodsCategoriesOutput {
    /// Top-level categories only.
    pub categories: Vec<GoodsCategory>,
}
