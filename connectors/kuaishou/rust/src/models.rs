// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Select a page of videos belonging to the authorized user.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct ListUserVideosInput {
    /// Last photo ID on the previous page. Blank starts at the first page.
    pub cursor: String,
}

/// One bounded page of authorized video metadata.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(rename_all = "camelCase")]
pub struct UserVideosPage {
    /// Videos in provider order.
    pub videos: Vec<UserVideo>,
    /// Last photo ID, or empty when the page is empty.
    pub next_cursor: String,
}

/// Public fields for one video.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(rename_all = "camelCase")]
pub struct UserVideo {
    /// Stable provider identifier.
    #[serde(rename = "photoID")]
    pub photo_id: String,
    /// Title or caption.
    pub caption: String,
    /// Creation time in Unix milliseconds.
    pub created_at_milliseconds: i64,
    /// Reported number of likes.
    pub like_count: i64,
    /// Reported number of comments.
    pub comment_count: i64,
    /// Reported view count.
    pub view_count: i64,
    /// Whether processing is still underway.
    pub pending: bool,
}
