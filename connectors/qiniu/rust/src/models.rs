// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Input for the bucket list query.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBucketsInput {}
/// Provider-reported bucket list.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBucketsOutput {
    /// Bucket names in provider order. An account may own no buckets.
    pub buckets: Vec<String>,
}
