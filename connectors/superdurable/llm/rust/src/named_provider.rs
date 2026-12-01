// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Regional endpoints and generation defaults for the connector's named providers.

use crate::{
    chat_provider::ChatProvider,
    exchange::{GenerationExchange, Protocol},
};
use dex_connectors_sdk::{
    ValidationError,
    textgen::{ModelIdRule, TextGenerationRequest},
};
use std::time::Duration;

/// Resolved routing and limits for one named provider. Contains no credentials.
pub struct NamedProvider {
    /// Protocol used to encode and decode generation requests.
    pub protocol: Protocol,
    /// Fixed provider endpoint for the selected region.
    pub base_url: &'static str,
    /// Canonical configured model or provider default.
    pub model: String,
    /// Maximum duration of one provider exchange.
    pub request_timeout: Duration,
    /// Maximum bytes consumed from one generation response.
    pub max_response_bytes: usize,
}

impl NamedProvider {
    /// Resolve a named provider and served region. Empty region selects global and a zero byte limit selects the provider default.
    pub fn resolve(
        provider: &str,
        region: &str,
        model: &str,
        max_response_bytes: i64,
    ) -> Result<Self, ValidationError> {
        Self::resolve_with_model_list(provider, region, model, max_response_bytes, &[], &[])
    }

    /// Resolve a named provider and validate the optional picker entries and their context-window sizes.
    /// Request-level model overrides remain independent of the picker.
    pub fn resolve_with_model_list(
        provider: &str,
        region: &str,
        model: &str,
        max_response_bytes: i64,
        models: &[String],
        model_context_window_tokens: &[String],
    ) -> Result<Self, ValidationError> {
        let (protocol, default_model) = match provider {
            "openai" => (Protocol::Responses, "gpt-6-sol"),
            "anthropic" => (Protocol::Claude, "claude-sonnet-5"),
            "gemini" => (Protocol::Gemini, "gemini-3.5-flash-lite"),
            "qwen" => (Protocol::Chat(ChatProvider::Qwen), "qwen3.7-plus"),
            "deepseek" => (Protocol::Chat(ChatProvider::DeepSeek), "deepseek-flash"),
            "meta" => (Protocol::Chat(ChatProvider::Meta), "muse-spark-1.3"),
            "mistral" => (Protocol::Chat(ChatProvider::Mistral), "mistral-large-2512"),
            "kimi" => (Protocol::Chat(ChatProvider::Kimi), "kimi-k2.6"),
            "xai" => (Protocol::Chat(ChatProvider::Xai), "grok-4.3"),
            _ => return Err(ValidationError::new("unknown named LLM provider")),
        };
        let base_url = match (provider, region) {
            ("openai", "" | "global") => "https://api.openai.com/v1",
            ("anthropic", "" | "global") => "https://api.anthropic.com",
            ("gemini", "" | "global") => "https://generativelanguage.googleapis.com/v1beta",
            ("qwen", "" | "global") => "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
            ("qwen", "hong-kong") => {
                "https://cn-hongkong.dashscope.aliyuncs.com/compatible-mode/v1"
            }
            ("qwen", "china") => "https://dashscope.aliyuncs.com/compatible-mode/v1",
            ("deepseek", "" | "global") => "https://api.deepseek.com",
            ("meta", "" | "global") => "https://api.meta.ai",
            ("mistral", "" | "global") => "https://api.mistral.ai/v1",
            ("mistral", "eu") => "https://api.eu.mistral.ai/v1",
            ("mistral", "us") => "https://api.us.mistral.ai/v1",
            ("kimi", "" | "global") => "https://api.moonshot.ai/v1",
            ("kimi", "china") => "https://api.moonshot.cn/v1",
            ("xai", "" | "global") => "https://api.x.ai/v1",
            ("xai", "us") => "https://us.api.x.ai/v1",
            _ => {
                return Err(ValidationError::new(
                    "provider does not serve the configured region",
                ));
            }
        };
        let model_rule = if protocol == Protocol::Gemini {
            ModelIdRule::PathSegment
        } else {
            ModelIdRule::Body
        };
        let model = model_rule.resolve(model, default_model)?;
        validate_model_list(model_rule, &model, models, model_context_window_tokens)?;
        let (seconds, default_bytes) = if provider == "deepseek" {
            (1170, 64 << 20)
        } else {
            (870, 8 << 20)
        };
        let max_response_bytes = if max_response_bytes == 0 {
            default_bytes
        } else {
            usize::try_from(max_response_bytes)
                .map_err(|_| ValidationError::new("invalid maximum response size"))?
        };
        Ok(Self {
            protocol,
            base_url,
            model,
            request_timeout: Duration::from_secs(seconds),
            max_response_bytes,
        })
    }

    /// Prepare a generation request using the selected provider. A request model overrides the connection model.
    pub fn prepare(
        &self,
        workspace_id: &str,
        input: &TextGenerationRequest,
    ) -> Result<GenerationExchange, ValidationError> {
        GenerationExchange::prepare(
            self.protocol,
            self.base_url,
            &self.model,
            workspace_id,
            input,
        )
    }
}

pub(crate) fn validate_model_list(
    rule: ModelIdRule,
    connection_model: &str,
    models: &[String],
    windows: &[String],
) -> Result<(), ValidationError> {
    use std::collections::HashSet;
    if models.len() > 100 {
        return Err(ValidationError::new(
            "configuration models holds more than 100 entries",
        ));
    }
    let mut listed = HashSet::new();
    for (index, entry) in models.iter().enumerate() {
        let model = rule.resolve(entry, "").map_err(|error| {
            ValidationError::new(format!(
                "configuration models entry {}: {}",
                index + 1,
                error.message()
            ))
        })?;
        if !listed.insert(model) {
            return Err(ValidationError::new(format!(
                "configuration models entry {} repeats an earlier entry",
                index + 1
            )));
        }
    }
    if !listed.is_empty() && !listed.contains(connection_model) {
        return Err(ValidationError::new(
            "configuration model must be one of the models entries",
        ));
    }
    let mut configured = HashSet::new();
    for (index, entry) in windows.iter().enumerate() {
        let invalid = |message: &str| {
            ValidationError::new(format!(
                "configuration modelContextWindowTokens entry {} {message}",
                index + 1
            ))
        };
        let (model, tokens) = entry
            .rsplit_once('=')
            .ok_or_else(|| invalid("entry must be written as <model ID>=<tokens>"))?;
        let model = rule
            .resolve(model, "")
            .map_err(|error| invalid(error.message()))?;
        let tokens = tokens.trim();
        if tokens.len() > 9
            || !tokens.bytes().all(|b| b.is_ascii_digit())
            || !tokens
                .parse::<u32>()
                .is_ok_and(|count| (1..=100_000_000).contains(&count))
        {
            return Err(invalid("tokens must be a whole number from 1 to 100000000"));
        }
        if !listed.contains(&model) {
            return Err(invalid("names a model that models does not list"));
        }
        if !configured.insert(model) {
            return Err(invalid("repeats an earlier model"));
        }
    }
    Ok(())
}
