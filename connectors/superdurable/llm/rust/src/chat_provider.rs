// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Model-specific settings for Chat Completions providers.
use dex_connectors_sdk::{FailureKind, textgen::ErrorOutcome};
use regex::Regex;
use std::sync::LazyLock;

/// Chat Completions provider selected by the connection.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ChatProvider {
    /// The openai-compatible Chat Completions dialect.
    Gateway,
    /// The deepseek Chat Completions dialect.
    DeepSeek,
    /// The meta Chat Completions dialect.
    Meta,
    /// The mistral Chat Completions dialect.
    Mistral,
    /// The kimi Chat Completions dialect.
    Kimi,
    /// The xai Chat Completions dialect.
    Xai,
    /// The qwen Chat Completions dialect.
    Qwen,
}

pub(crate) struct ChatSettings {
    pub efforts: &'static [&'static str],
    pub maximum_temperature: Option<f64>,
    pub token_field: &'static str,
}

struct ModelRule {
    pattern: Regex,
    efforts: &'static [&'static str],
    completion_token_field: bool,
}

impl ChatProvider {
    pub(crate) fn settings(self, model: &str) -> ChatSettings {
        let (efforts, maximum_temperature): (&[&str], Option<f64>) = match self {
            Self::Gateway => (&[], Some(2.0)),
            Self::DeepSeek => (&["none", "low", "high", "max"], None),
            Self::Meta => (&["minimal", "low", "medium", "high", "xhigh"], Some(2.0)),
            Self::Mistral => (&[], Some(1.5)),
            Self::Kimi => (&[], None),
            Self::Xai => (&["low", "medium", "high", "xhigh"], Some(2.0)),
            Self::Qwen => (&[], Some(1.9999999999999998)),
        };
        let mut settings = ChatSettings {
            efforts,
            maximum_temperature,
            token_field: if matches!(self, Self::Meta | Self::Kimi | Self::Xai) {
                "max_completion_tokens"
            } else {
                "max_tokens"
            },
        };
        for (provider, rule) in MODEL_RULES.iter() {
            if *provider == self && rule.pattern.is_match(model) {
                settings.efforts = rule.efforts;
                if rule.completion_token_field {
                    settings.token_field = "max_completion_tokens";
                }
                break;
            }
        }
        settings
    }

    /// Classify a non-success HTTP status or an error object delivered inside a successful response.
    pub fn classify_error(self, status: Option<u16>, tokens: &[String]) -> ErrorOutcome {
        let has = |names: &[&str]| tokens.iter().any(|token| names.contains(&token.as_str()));
        match self {
            Self::Qwen if has(&["data_inspection_failed", "DataInspectionFailed"]) => {
                ErrorOutcome::Blocked
            }
            Self::Qwen
                if (status == Some(400) && has(&["Arrearage"]))
                    || (status == Some(403) && has(&["AllocationQuota.FreeTierOnly"]))
                    || (status == Some(429)
                        && has(&[
                            "CommodityNotPurchased",
                            "PrepaidBillOverdue",
                            "PostpaidBillOverdue",
                            "BudgetLimitExceeded",
                        ])) =>
            {
                ErrorOutcome::ProviderRejected(FailureKind::QuotaExhausted)
            }
            Self::Meta if status == Some(400) && has(&["content_policy_violation"]) => {
                ErrorOutcome::Blocked
            }
            Self::Meta | Self::Kimi if status == Some(501) => {
                ErrorOutcome::ProviderRejected(FailureKind::ProviderRejection)
            }
            Self::Meta
                if has(&[
                    "server_error",
                    "server_shutting_down",
                    "service_overloaded",
                    "backend_unavailable",
                ]) =>
            {
                ErrorOutcome::Retry(FailureKind::Availability)
            }
            Self::Meta if has(&["rate_limit_error", "rate_limit_exceeded"]) => {
                ErrorOutcome::Retry(FailureKind::RateLimit)
            }
            Self::Kimi if has(&["content_filter"]) => ErrorOutcome::Blocked,
            Self::Kimi if has(&["exceeded_current_quota_error"]) => {
                ErrorOutcome::ProviderRejected(FailureKind::QuotaExhausted)
            }
            Self::Kimi if has(&["engine_overloaded_error"]) => {
                ErrorOutcome::Retry(FailureKind::Availability)
            }
            Self::Kimi if has(&["rate_limit_reached_error"]) => {
                ErrorOutcome::Retry(FailureKind::RateLimit)
            }
            Self::Kimi if has(&["server_error", "unexpected_output", "server_unavailable"]) => {
                ErrorOutcome::Retry(FailureKind::Availability)
            }
            _ => status.map_or(
                ErrorOutcome::InvalidResponse,
                ErrorOutcome::from_http_status,
            ),
        }
    }

    pub(crate) fn paths(self) -> &'static [&'static str] {
        match self {
            Self::Xai => &["/code"],
            Self::Mistral => &["/type", "/code"],
            _ => &["/error/type", "/error/code"],
        }
    }
}

static MODEL_RULES: LazyLock<Vec<(ChatProvider, ModelRule)>> = LazyLock::new(|| {
    let rule = |provider, pattern, efforts, completion_token_field| {
        (
            provider,
            ModelRule {
                pattern: Regex::new(pattern).expect("built-in chat model pattern"),
                efforts,
                completion_token_field,
            },
        )
    };
    vec![
        rule(
            ChatProvider::Meta,
            r"^muse-spark-1\.3$",
            &["minimal", "low", "medium", "high", "xhigh", "max"],
            false,
        ),
        rule(
            ChatProvider::Mistral,
            r"^mistral-(small-(2603|latest)|medium-(3|3-5|latest))$",
            &["none", "high"],
            false,
        ),
        rule(
            ChatProvider::Kimi,
            r"^kimi-k3",
            &["low", "high", "max"],
            false,
        ),
        rule(
            ChatProvider::Xai,
            r"^grok-4\.3(-latest)?$",
            &["none", "low", "medium", "high", "xhigh"],
            false,
        ),
        rule(
            ChatProvider::Xai,
            r"^(grok-4\.5(-latest)?|grok-build-latest)$",
            &["low", "medium", "high"],
            false,
        ),
        rule(
            ChatProvider::Xai,
            r"^(grok-4\.20(-.+)?|grok-build-0\.1|grok-code-fast(-1(-0825)?)?)$",
            &[],
            false,
        ),
        rule(
            ChatProvider::Qwen,
            r"^qwen3\.8-(max|max-0902|flash)$",
            &["none", "low", "medium", "xhigh"],
            true,
        ),
        rule(
            ChatProvider::Qwen,
            r"^qwen3\.8-27b$",
            &["none", "low", "medium", "xhigh"],
            false,
        ),
        rule(
            ChatProvider::Qwen,
            r"^qwen3\.8-2\.4t-a95b$",
            &["low", "medium", "xhigh"],
            false,
        ),
        rule(
            ChatProvider::Qwen,
            r"^qwen3\.([5-9]-(plus|flash)(-[0-9]{4}-[0-9]{2}-[0-9]{2})?|[7-9]-max(-preview|-[0-9]{4}-[0-9]{2}-[0-9]{2})?)$",
            &[],
            true,
        ),
    ]
});
