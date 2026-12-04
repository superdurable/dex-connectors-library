// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// Inputs to listCollections.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListCollectionsInput {
    /// 24-character hexadecimal Webflow site ID.
    pub site_id: String,
}

/// Provider document returned by listCollections.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ListCollectionsOutput {
    /// Complete provider JSON with its original number tokens. Empty on failure.
    pub data: Option<Box<RawValue>>,
}

/// Inputs to getCollection.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetCollectionInput {
    /// 24-character hexadecimal CMS collection ID.
    pub collection_id: String,
}

/// Provider document returned by getCollection.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct GetCollectionOutput {
    /// Complete provider JSON with its original number tokens. Empty on failure.
    pub data: Option<Box<RawValue>>,
}

/// Inputs to listCollectionItems.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListCollectionItemsInput {
    /// 24-character hexadecimal CMS collection ID.
    pub collection_id: String,
    /// Page size up to 100. Zero uses the provider default.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Zero-based page offset.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// Provider document returned by listCollectionItems.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ListCollectionItemsOutput {
    /// Complete provider JSON with its original number tokens. Empty on failure.
    pub data: Option<Box<RawValue>>,
}

/// Inputs to getCollectionItem.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetCollectionItemInput {
    /// 24-character hexadecimal CMS collection ID.
    pub collection_id: String,
    /// 24-character hexadecimal CMS item ID.
    pub item_id: String,
}

/// Provider document returned by getCollectionItem.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct GetCollectionItemOutput {
    /// Complete provider JSON with its original number tokens. Empty on failure.
    pub data: Option<Box<RawValue>>,
}
