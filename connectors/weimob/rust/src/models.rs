// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Empty input. The connection identifies the authorized store.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
pub struct GetStoreBasicInput {}
/// Public store profile returned by Weimob.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct StoreBasic {
    /// Weimob BOS identifier.
    #[serde(rename = "storeID")]
    pub store_id: i64,
    /// Store display name.
    pub name: String,
    /// Store logo URL when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub logo: String,
    /// Store introduction when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
}
