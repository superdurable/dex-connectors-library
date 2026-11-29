// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Public domain to look up.
#[derive(Debug, Default, Clone, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetSiteTDKInput {
    /// Lowercase hostname without a scheme, port, or path.
    pub domain: String,
}

/// Public metadata returned by the Chinaz index.
#[derive(Debug, Default, Clone, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SiteTDK {
    /// Requested domain.
    pub domain: String,
    /// Indexed page title.
    pub title: String,
    /// Indexed keywords.
    pub keywords: String,
    /// Indexed site description.
    pub description: String,
    /// Site IP address reported by Chinaz.
    pub ip_address: String,
}
