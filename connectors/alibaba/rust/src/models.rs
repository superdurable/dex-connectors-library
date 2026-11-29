// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Selection for the ECS regions query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DescribeRegionsInput {}

/// ECS regions returned by Alibaba.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DescribeRegionsOutput {
    /// All regions in provider order, including sold-out regions.
    pub regions: Vec<ECSRegion>,
}

/// An advertised Alibaba Cloud ECS region.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ECSRegion {
    /// Canonical ECS region ID.
    pub region_id: String,
    /// Provider-localized region name.
    pub local_name: String,
    /// Public API host for the region.
    pub endpoint: String,
    /// Either available or soldOut.
    pub status: String,
}
