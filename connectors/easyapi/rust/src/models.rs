// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// An authorized company's uppercase alphanumeric tax number.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QueryShopInput {
    /// Taxpayer identification number, 15 or 17–20 ASCII characters.
    pub tax_number: String,
}

/// The public service configuration for the selected invoicing company.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ShopResult {
    /// Positive EasyAPI company identifier.
    pub shop_id: i64,
    /// Registered company name.
    pub name: String,
    /// One for active, zero for expired, or minus one for inactive.
    pub api_state: i64,
    /// Provider-local service expiry, or an empty string if absent.
    pub end_time: String,
}
