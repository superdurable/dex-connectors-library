// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Selects one drive folder and continuation.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListFolderFilesInput {
    /// Immutable drive ID.
    pub drive_id: String,
    /// Folder ID, or 0 for root.
    pub parent_id: String,
    /// Opaque continuation token. Blank starts the first page.
    pub page_token: String,
}
/// One WPS file or folder without its contents.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FileMetadata {
    /// File ID.
    pub id: String,
    /// File or folder name.
    pub name: String,
    /// Provider file type.
    pub r#type: String,
    /// Size in bytes.
    pub size_bytes: i64,
}
/// One page of WPS file metadata.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListFolderFilesOutput {
    /// File metadata from the selected page.
    pub items: Vec<FileMetadata>,
    /// Continuation token, or blank at the end.
    pub next_page_token: String,
}
