// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Empty input for the public industry taxonomy lookup.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct ListIndustriesInput {}
/// Public industry filter labels in provider order.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct ListIndustriesOutput {
    /// Industry names suitable for search filters.
    pub industries: Vec<String>,
}
