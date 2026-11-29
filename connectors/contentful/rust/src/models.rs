// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;

/// Read a published entry.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetEntryInput {
    /// Contentful space ID.
    #[serde(default)]
    pub space_id: String,
    /// Contentful environment ID.
    #[serde(default)]
    pub environment_id: String,
    /// Published entry ID.
    #[serde(default)]
    pub entry_id: String,
}

/// Complete published Contentful response.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetEntryOutput {
    /// Provider JSON, absent on failure.
    #[serde(default)]
    pub data: Option<Box<RawValue>>,
}

/// List one page of published entries.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListEntriesInput {
    /// Contentful space ID.
    #[serde(default)]
    pub space_id: String,
    /// Contentful environment ID.
    #[serde(default)]
    pub environment_id: String,
    /// Maximum page size from 1 to 1000. Zero uses the provider default.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Nonnegative offset. Zero selects the first page.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub skip: i64,
}

/// Complete published Contentful response.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListEntriesOutput {
    /// Provider JSON, absent on failure.
    #[serde(default)]
    pub data: Option<Box<RawValue>>,
}

/// Read a published asset.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetAssetInput {
    /// Contentful space ID.
    #[serde(default)]
    pub space_id: String,
    /// Contentful environment ID.
    #[serde(default)]
    pub environment_id: String,
    /// Published asset ID.
    #[serde(default)]
    pub asset_id: String,
}

/// Complete published Contentful response.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ContentfulReadOutput {
    /// Provider JSON, absent on failure.
    #[serde(default)]
    pub data: Option<Box<RawValue>>,
}

/// Select a page in one Contentful environment.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ContentfulPageInput {
    /// Contentful space ID.
    #[serde(default)]
    pub space_id: String,
    /// Contentful environment ID.
    #[serde(default)]
    pub environment_id: String,
    /// Maximum page size from 1 to 1000. Zero uses the provider default.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Nonnegative offset. Zero selects the first page.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub skip: i64,
}

/// Read a published content type.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetContentTypeInput {
    /// Contentful space ID.
    #[serde(default)]
    pub space_id: String,
    /// Contentful environment ID.
    #[serde(default)]
    pub environment_id: String,
    /// Content type ID.
    #[serde(default)]
    pub content_type_id: String,
}

/// Read the space metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetSpaceInput {
    /// Contentful space ID.
    #[serde(default)]
    pub space_id: String,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
