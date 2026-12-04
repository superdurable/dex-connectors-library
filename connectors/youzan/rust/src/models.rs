// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Empty input. The connection identifies the authorized shop.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct GetShopBasicInput {}

/// Stable shop identity and public metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ShopBasic {
    /// Positive Youzan kdt_id.
    #[serde(rename = "shopID")]
    pub shop_id: i64,
    /// Shop display name.
    pub name: String,
    /// Shop logo URL, when provided.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub logo: String,
    /// Shop homepage, when provided.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// Organization role assigned by Youzan.
    pub role: i64,
    /// Commerce product line.
    pub line_of_business: i64,
}
