// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Selection for the ECS regions query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DescribeRegionsInput {
    /// Maximum page size, from 1 to 20. Zero selects 10.
    pub max_results: i64,
    /// Continuation token from the previous page or empty for the first page.
    pub next_token: String,
}

/// ECS regions returned by Volcengine.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DescribeRegionsOutput {
    /// Region IDs in provider order.
    pub region_ids: Vec<String>,
    /// Continuation token or empty on the final page.
    pub next_token: String,
}
