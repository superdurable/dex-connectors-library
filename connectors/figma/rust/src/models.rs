// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::collections::BTreeMap;

/// Select a file or branch.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct GetFileInput {
    /// Key from the Figma file URL.
    pub file_key: String,
}

/// Select the file or branch whose comments to read.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct GetFileCommentsInput {
    /// Key from the Figma file URL.
    pub file_key: String,
}

/// Select specific document subtrees from a file or branch.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct GetFileNodesInput {
    /// Key from the Figma file URL.
    pub file_key: String,
    /// One to 100 node IDs in the form 1:2.
    pub node_ids: Vec<String>,
}

/// File metadata and document tree.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct File {
    /// File display name.
    pub name: String,
    /// Provider timestamp, or empty when absent.
    pub last_modified: String,
    /// Complete document as raw JSON, absent on a terminal failure.
    pub document: Option<Box<RawValue>>,
}

/// Comments in provider order.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct FileComments {
    /// Comments returned for the file.
    pub comments: Vec<FileComment>,
}

/// One comment on a file.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct FileComment {
    /// Provider-assigned comment identifier.
    pub id: String,
    /// Comment text.
    pub message: String,
}

/// File metadata and the requested node subtrees.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct FileNodes {
    /// File display name.
    pub name: String,
    /// Provider timestamp, or empty when absent.
    pub last_modified: String,
    /// Node documents keyed by provider node ID.
    pub nodes: BTreeMap<String, FileNode>,
}

/// One selected Figma document node.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct FileNode {
    /// Complete node document as raw JSON.
    pub document: Box<RawValue>,
}
