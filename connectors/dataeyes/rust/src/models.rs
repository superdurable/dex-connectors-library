// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Input for the ReadWebPage Query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReadWebPageInput {
    /// Public HTTPS page URL without credentials, query or fragment.
    pub url: String,
}

/// Output for the ReadWebPage Query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReadWebPageOutput {
    /// Page title when available.
    pub title: String,
    /// Extracted Markdown, at most 100000 UTF-8 bytes.
    pub markdown: String,
}
