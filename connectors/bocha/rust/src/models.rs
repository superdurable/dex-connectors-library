// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Search ranked public web pages.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct SearchWebInput {
    /// Public search phrase.
    #[serde(default)]
    pub query: String,
}

/// Metadata for one matching page.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct WebResult {
    /// Title of the matching page.
    pub title: String,
    /// HTTPS address of the public page.
    pub url: String,
    /// Short excerpt supplied by the provider.
    pub snippet: String,
}

/// Matching results in provider order.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct SearchWebOutput {
    /// Bounded matching results.
    pub results: Vec<WebResult>,
}
