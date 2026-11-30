// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Request all zones accessible to the connected account.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct DescribeZonesInput {}
/// Up to 100 zones and the total number matching the query.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ZonesPage {
    /// Accessible zones in provider order.
    pub zones: Vec<Zone>,
    /// Number of matching zones across all pages.
    pub total_count: i64,
}
/// Provider identifier and availability of one zone.
#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Zone {
    /// QingCloud zone identifier.
    pub zone_id: String,
    /// Provider status, one of active, faulty and defunct.
    pub status: String,
}
