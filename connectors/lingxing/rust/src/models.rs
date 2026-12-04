// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Select all stores authorized to the connected application.
#[derive(Clone, Debug, Default, serde::Deserialize, serde::Serialize)]
pub struct ListStoresInput {}
/// Selected Amazon store metadata.
#[derive(Clone, Debug, Default, serde::Deserialize, serde::Serialize)]
pub struct Store {
    /// Stable Lingxing seller identifier.
    #[serde(rename = "storeID")]
    pub store_id: i64,
    /// Store display name.
    pub name: String,
    /// Amazon region abbreviation.
    pub region: String,
    /// Marketplace country.
    pub country: String,
    /// Synchronization state from zero through three.
    pub status: i64,
}
/// Up to 200 authorized stores in provider order.
#[derive(Clone, Debug, Default, serde::Deserialize, serde::Serialize)]
pub struct StoreList {
    /// Selected metadata for the returned stores.
    pub stores: Vec<Store>,
    /// Whether additional stores were omitted.
    pub truncated: bool,
}
