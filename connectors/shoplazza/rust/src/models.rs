// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
/// Request metadata for the connected store.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct GetShopInput {}
/// Identity and currency metadata for one store.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct GetShopOutput {
    /// Positive signed 64-bit store ID.
    pub id: i64,
    /// Store display name.
    pub name: String,
    /// Public store domain.
    pub domain: String,
    /// Three-byte billing currency code.
    pub currency: String,
}
