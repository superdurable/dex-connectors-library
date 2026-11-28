// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Prompt and token budget for one completion.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GenerateTextInput {
    /// Nonempty user prompt, at most 64 KiB of UTF-8.
    pub prompt: String,
    /// Maximum output tokens, from one to 4096. Zero selects 1024.
    #[serde(skip_serializing_if = "is_zero")]
    pub max_output_tokens: i64,
}

/// Token counts reported by the provider.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TokenUsage {
    /// Tokens in the request context.
    pub prompt_tokens: i64,
    /// Tokens in the generated response.
    pub completion_tokens: i64,
    /// Provider-reported total token count.
    pub total_tokens: i64,
}

/// Bounded response and provider metadata.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GenerateTextOutput {
    /// Generated text, possibly partial on truncation.
    pub text: String,
    /// Model reported by the provider.
    pub model: String,
    /// Nonsecret provider completion identifier.
    pub response_id: String,
    /// Provider completion stop reason.
    pub finish_reason: String,
    /// Provider token accounting.
    pub usage: TokenUsage,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
