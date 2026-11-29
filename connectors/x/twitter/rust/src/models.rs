// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Selection for a public profile lookup.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetUserInput {
    /// Public handle without @.
    pub username: String,
}

/// Selection for a public Post lookup.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPostInput {
    /// Decimal Post ID from its public URL.
    pub post_id: String,
}

/// Query and pagination for recent Post search.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchRecentPostsInput {
    /// Search expression, up to 4096 UTF-8 bytes.
    pub query: String,
    /// Results per page, from 10 to 100. Zero uses the provider default.
    #[serde(skip_serializing_if = "is_zero")]
    pub max_results: i64,
    /// Opaque cursor from a prior page, or empty for the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_token: String,
}

/// Public X user identity and display name.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UserMetadata {
    /// Numeric X user ID.
    pub id: String,
    /// Public display name.
    pub name: String,
    /// Public handle returned by X.
    pub username: String,
}

/// Public Post ID and text.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PostMetadata {
    /// Numeric X Post ID.
    pub id: String,
    /// Public Post text.
    pub text: String,
}

/// One page of matching recent public Posts.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PostPage {
    /// Matching public Posts in provider order.
    pub data: Vec<PostMetadata>,
    /// Continuation token, or empty on the last page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_token: String,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
