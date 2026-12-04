// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Select a professional account.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetAccountInput {
    /// Professional Instagram account ID linked to a Page.
    pub ig_user_id: String,
}

/// Select one media object.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetMediaInput {
    /// Instagram media object ID.
    pub media_id: String,
}

/// Select a page of account media.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListMediaInput {
    /// Professional Instagram account ID.
    pub ig_user_id: String,
    /// Opaque cursor from the prior page, or empty for the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub after: String,
}

/// Public Instagram account identity and media count.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InstagramAccount {
    /// Stable account ID.
    pub id: String,
    /// Public Instagram username.
    pub username: String,
    /// Nonnegative published media count.
    pub media_count: i64,
}

/// Public Instagram media metadata.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InstagramMedia {
    /// Stable media ID.
    pub id: String,
    /// Caption, or empty if absent.
    pub caption: String,
    /// Raw publication timestamp from Meta.
    pub timestamp: String,
    /// Public HTTPS permalink, or empty if absent.
    pub permalink: String,
    /// Media type reported by Meta.
    pub media_type: String,
}

/// A bounded first or subsequent page of Instagram media.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MediaListPage {
    /// Media entries in provider order.
    pub media: Vec<InstagramMedia>,
    /// Opaque cursor for the next page, or empty when absent.
    pub next_cursor: String,
}
