// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
/// Request the regions accessible to the connected account.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct GetRegionInput {}
/// Region and zone records in provider order.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct GetRegionOutput {
    /// Regions and zones accessible to the account.
    pub regions: Vec<RegionInfo>,
}
/// Public fields of a UCloud region and zone.
#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct RegionInfo {
    /// Signed provider identifier.
    pub region_id: i64,
    /// Provider display name.
    pub region_name: String,
    /// Whether the provider marks this as the default.
    pub is_default: bool,
    /// Provider bitmap, which may be empty.
    pub bit_maps: String,
    /// Region code.
    pub region: String,
    /// Availability zone code.
    pub zone: String,
}
