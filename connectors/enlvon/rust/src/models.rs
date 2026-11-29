// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Search electricity policy cards.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct SearchPoliciesInput {
    /// Public search phrase.
    #[serde(default)]
    pub query: String,
    /// Return up to 50 cards. Zero requests the provider default.
    #[serde(default, rename = "topK", skip_serializing_if = "is_zero")]
    pub top_k: i64,
}

/// Metadata for one matching policy.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct PolicyCard {
    /// Policy title.
    pub title: String,
    /// Publication date supplied by the provider.
    pub date: String,
    /// Source identifier.
    pub source: String,
    /// Original document link as supplied by the provider.
    #[serde(rename = "originalURL")]
    pub original_url: String,
}

/// Matching policies in provider order.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct SearchPoliciesOutput {
    /// Bounded matching policies.
    pub policies: Vec<PolicyCard>,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
