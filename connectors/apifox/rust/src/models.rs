// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a project for a read-only OpenAPI export.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetProjectAPISummaryInput {
    /// Positive decimal ID from Apifox project settings.
    #[serde(rename = "projectID")]
    pub project_id: String,
}

/// Summary of the exported OpenAPI document.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetProjectAPISummaryOutput {
    /// OpenAPI info title, up to 256 UTF-8 bytes.
    pub title: String,
    /// OpenAPI info version, up to 64 UTF-8 bytes.
    pub version: String,
    /// Number of HTTP method entries across all paths.
    pub endpoint_count: usize,
}
