// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Portable input, output, and model selection for generateText queries.
mod schema;
use crate::ValidationError;
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};

/// Selects validation according to how a model identifier reaches the provider.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ModelIdRule {
    /// Opaque JSON body value, up to 256 printable ASCII bytes without spaces.
    Body,
    /// A single URL path component, optionally prefixed with models/.
    PathSegment,
}

impl ModelIdRule {
    /// Prefer a nonblank request override and return the canonical provider ID.
    /// Validation errors omit the supplied identifier.
    pub fn resolve(
        self,
        request_model: &str,
        connection_model: &str,
    ) -> Result<String, ValidationError> {
        let requested = request_model.trim();
        let model = if requested.is_empty() {
            connection_model.trim()
        } else {
            requested
        };
        match self {
            Self::Body
                if (1..=256).contains(&model.len())
                    && model.bytes().all(|byte| byte.is_ascii_graphic()) =>
            {
                Ok(model.into())
            }
            Self::Body => Err(ValidationError::new(
                "model ID must be 1 to 256 printable ASCII characters without spaces",
            )),
            Self::PathSegment => {
                let segment = model.strip_prefix("models/").unwrap_or(model);
                if segment.len() <= 128
                    && segment
                        .as_bytes()
                        .first()
                        .is_some_and(u8::is_ascii_alphanumeric)
                    && segment
                        .bytes()
                        .all(|byte| byte.is_ascii_alphanumeric() || b"._-".contains(&byte))
                {
                    Ok(segment.into())
                } else {
                    Err(ValidationError::new(
                        "model ID must start with a letter or digit and contain at most 128 letters, digits, '.', '_', or '-'",
                    ))
                }
            }
        }
    }
}

/// One text-only conversation turn.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Message {
    /// The sender, either user or assistant.
    pub role: String,
    /// Nonempty message text.
    pub text: String,
}

/// Requested structured object and its original application schema.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct StructuredOutput {
    /// Provider schema identifier.
    pub name: String,
    /// Optional instructions describing the expected object.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Portable JSON object schema to enforce on the response.
    pub schema: Option<Map<String, Value>>,
}

/// Input shared across text-generation providers.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TextGenerationRequest {
    /// Override the configured model when nonblank.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub model: String,
    /// Optional system instructions.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub instructions: String,
    /// Ordered messages, with at least one turn.
    pub messages: Vec<Message>,
    /// Optional structured output schema.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub structured_output: Option<StructuredOutput>,
    /// Token budget, including reasoning when counted by the provider. Zero uses its default.
    #[serde(skip_serializing_if = "is_zero")]
    pub max_output_tokens: i64,
    /// Optional sampling temperature. An explicit zero must reach the provider.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub temperature: Option<f64>,
    /// Optional reasoning effort validated against the chosen model.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub reasoning_effort: String,
}

impl TextGenerationRequest {
    /// Validate conversation turns and the output token budget before provider-specific processing.
    pub fn validate_conversation(&self) -> Result<(), ValidationError> {
        if self.messages.is_empty() {
            return Err(ValidationError::new("at least one message is required"));
        }
        for message in &self.messages {
            if !matches!(message.role.as_str(), "user" | "assistant") {
                return Err(ValidationError::new(
                    "message role must be user or assistant",
                ));
            }
            if message.text.is_empty() {
                return Err(ValidationError::new("every message requires text"));
            }
        }
        if self.max_output_tokens < 0 {
            return Err(ValidationError::new("maxOutputTokens cannot be negative"));
        }
        Ok(())
    }
}

/// Token counts for one request; an unreported count defaults to zero.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Usage {
    /// Prompt tokens including cached input.
    pub input_tokens: i64,
    /// Cached subset of the prompt tokens.
    #[serde(skip_serializing_if = "is_zero")]
    pub cached_input_tokens: i64,
    /// Generated tokens including reasoning.
    pub output_tokens: i64,
    /// Reasoning subset of the generated tokens.
    #[serde(skip_serializing_if = "is_zero")]
    pub reasoning_tokens: i64,
    /// Provider-reported or calculated total.
    pub total_tokens: i64,
}

impl Usage {
    /// Validate provider counts and fill an unreported total from input plus output tokens.
    pub fn complete(mut self) -> Result<Self, ValidationError> {
        if [
            self.input_tokens,
            self.cached_input_tokens,
            self.output_tokens,
            self.reasoning_tokens,
            self.total_tokens,
        ]
        .into_iter()
        .any(|v| v < 0)
        {
            return Err(ValidationError::new(
                "provider reported negative token usage",
            ));
        }
        if self.total_tokens == 0 {
            self.total_tokens = self
                .input_tokens
                .checked_add(self.output_tokens)
                .ok_or_else(|| {
                    ValidationError::new("provider token usage exceeds the supported range")
                })?;
        }
        Ok(self)
    }
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// Provider-neutral generateText result, including metadata for non-text branches.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TextGenerationResponse {
    /// Generated or truncated answer. Other branches carry an empty string.
    pub text: String,
    /// Validated identifier used in the request.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub requested_model: String,
    /// Model identifier returned by the provider.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub served_model: String,
    /// Provider response ID used by the receipt.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub response_id: String,
    /// Portable finish reason: stop, length, contentPolicy, or refusal.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub finish_reason: String,
    /// Recognized provider finish token.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub provider_finish_reason: String,
    /// Usage reported for this generation.
    pub usage: Usage,
}

mod error_outcome;
pub use error_outcome::ErrorOutcome;
