// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Offset-paginated lookup of accessible boards.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBoardsInput {
    /// Search boards by name or description. Leave blank for all accessible boards.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub query: String,
    /// Zero-based page start.
    pub offset: i64,
    /// Board count to request, from 1 to 50.
    pub limit: i64,
}

/// Boards and the provider's offset and total.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardsPage {
    /// Board identities on this page.
    pub boards: Vec<BoardMetadata>,
    /// Zero-based page start.
    pub offset: i64,
    /// Number of matching boards.
    pub total: i64,
}

/// Selects a board by the ID from its board URL.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetBoardInput {
    /// Non-secret Miro board ID.
    pub board_id: String,
}

/// Identifies a board without returning its extended resource details.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardMetadata {
    /// Miro board ID.
    pub id: String,
    /// Board title.
    pub name: String,
}

/// Cursor-paginated lookup of items from one board.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBoardItemsInput {
    /// Miro board ID.
    pub board_id: String,
    /// Cursor from the previous page. Leave blank to start.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
    /// Item count to request, from 10 to 50.
    pub limit: i64,
}

/// Items and their continuation cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardItemsPage {
    /// Item identities and any exposed content.
    pub items: Vec<BoardItemMetadata>,
    /// Cursor for the next page. Empty means pagination ended.
    pub cursor: String,
}

/// Identifies an item on a Miro board.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetBoardItemInput {
    /// Miro board ID.
    pub board_id: String,
    /// Miro item ID, as returned by listBoardItems.
    pub item_id: String,
}

/// Provider item identity and optional visible content.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardItemMetadata {
    /// Stable item ID.
    pub id: String,
    /// Miro item type, such as sticky_note.
    #[serde(rename = "type")]
    pub item_type: String,
    /// Text or HTML returned by the provider. Treat it as untrusted content.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub content: String,
}

/// Offset-paginated lookup of the members of one board.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBoardMembersInput {
    /// Miro board ID.
    pub board_id: String,
    /// Zero-based page start.
    pub offset: i64,
    /// Member count to request, from 1 to 50.
    pub limit: i64,
}

/// One page of board member identities and roles.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardMembersPage {
    /// Members on this page.
    pub members: Vec<BoardMember>,
    /// Zero-based page start.
    pub offset: i64,
    /// Number of members reported by Miro.
    pub total: i64,
}

/// Identifies a board member and their current role.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardMember {
    /// Stable Miro member ID.
    pub id: String,
    /// Miro board role, such as viewer.
    pub role: String,
}
