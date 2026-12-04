// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// One bounded page of IAM users.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListUsersInput {
    /// Continuation marker from the previous page, or empty to start.
    pub marker: String,
    /// Requested page size from 1 to 100. Zero selects 100.
    pub max_items: i64,
}
/// Public IAM identity fields.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct IAMUser {
    /// Stable IAM user ID.
    pub user_id: String,
    /// IAM user name.
    pub user_name: String,
}
/// IAM users in provider order and the continuation marker.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListUsersOutput {
    /// Returned identifiers and names.
    pub users: Vec<IAMUser>,
    /// Whether another page is available.
    pub has_more: bool,
    /// Marker for the next page, or empty on the last page.
    pub next_marker: String,
}
