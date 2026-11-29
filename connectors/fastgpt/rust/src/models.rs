// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select FastGPT knowledge base metadata for this query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetDatasetDetailsInput {
    /// Knowledge base ID copied from its FastGPT URL.
    pub id: String,
}

/// Public FastGPT knowledge base metadata returned to the Flow.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetDatasetDetailsOutput {
    /// ID assigned to the knowledge base.
    pub id: String,
    /// Knowledge base title.
    pub name: String,
    /// Provider knowledge base type.
    pub r#type: String,
    /// Provider knowledge base status.
    pub status: String,
}
