// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Spark chat completion from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;

use std::sync::Arc;
use std::time::{Duration, SystemTime};

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, parse_retry_after,
    read_bounded_body,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, SecretString, ValidationError,
};
use serde::{Deserialize, Serialize};

/// The bounded user prompt sent to Spark.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct CreateChatCompletionInput {
    /// Nonblank UTF-8 prompt of at most 2,000 Unicode scalar values.
    pub prompt: String,
}
/// Assistant answer, selected model and provider-reported token counts.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ChatCompletion {
    /// Nonempty assistant answer.
    pub content: String,
    /// Model selected by the connection.
    pub model: String,
    /// Billed input tokens reported by Spark.
    pub prompt_tokens: i64,
    /// Billed output tokens reported by Spark.
    pub completion_tokens: i64,
    /// Total token count reported by Spark.
    pub total_tokens: i64,
}
/// Settings for a single provider request.
pub struct Config {
    /// Spark API host root. Defaults to the production Spark endpoint.
    pub base_url: String,
    /// One of lite, generalv3, pro-128k or 4.0Ultra. Defaults to lite.
    pub model: String,
    /// Maximum generated tokens, from 1 to 4096. Defaults to 512.
    pub max_output_tokens: i64,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://spark-api-open.xf-yun.com".into(),
            model: "lite".into(),
            max_output_tokens: 512,
            timeout: Duration::from_secs(45),
            max_response_bytes: 131072,
        }
    }
}

/// Spark text generation query. Each invocation resolves the current API password.
pub struct CreateChatCompletionOperation {
    endpoint: String,
    model: String,
    max_output_tokens: i64,
    max_response_bytes: usize,
    passwords: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}

impl CreateChatCompletionOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("iflytek", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Spark connection is missing")?;
        if entry.provider != "iflytek" {
            return Err("Spark project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "model" | "maxOutputTokens" | "baseUrl" | "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") => {}
                "model" => config.model = value.as_str().ok_or("Invalid Spark model")?.into(),
                "maxOutputTokens" => {
                    config.max_output_tokens = value.as_i64().ok_or("Invalid Spark token limit")?
                }
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Spark API root")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = if let Some(text) = value.as_str() {
                        parse_timeout(text).ok_or("invalid Spark timeout")?
                    } else {
                        Duration::from_nanos(
                            value
                                .as_i64()
                                .and_then(|v| u64::try_from(v).ok())
                                .ok_or("invalid Spark timeout")?,
                        )
                    };
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Spark response size setting")?
                }
                _ => return Err("unknown Spark setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Spark credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("apiPassword")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Spark API password")?,
                ))
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
    pub fn new(
        mut config: Config,
        passwords: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        if config.timeout.is_zero() {
            config.timeout = Config::default().timeout;
        }
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(config, passwords, http)
    }

    /// Bind the credential source and a caller-owned transport. Empty settings use the manifest defaults.
    pub fn with_http_client(
        config: Config,
        passwords: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let root = if config.base_url.is_empty() {
            defaults.base_url
        } else {
            config.base_url
        };
        let root = sdk::providerhttp::validate_base_url(&root)?;
        if root
            .split_once("://")
            .is_none_or(|(_, host)| host.contains('/'))
        {
            return Err(ValidationError::new("Spark API URL must be a host root"));
        }
        let model = if config.model.is_empty() {
            defaults.model
        } else {
            config.model
        };
        let max_output_tokens = if config.max_output_tokens == 0 {
            defaults.max_output_tokens
        } else {
            config.max_output_tokens
        };
        if !matches!(
            model.as_str(),
            "lite" | "generalv3" | "pro-128k" | "4.0Ultra"
        ) || !(1..=4096).contains(&max_output_tokens)
        {
            return Err(ValidationError::new("Invalid Spark model or token limit"));
        }
        Ok(Self {
            endpoint: format!("{root}/v1/chat/completions"),
            model,
            max_output_tokens,
            max_response_bytes: if config.max_response_bytes == 0 {
                defaults.max_response_bytes
            } else {
                config.max_response_bytes
            },
            passwords,
            http,
        })
    }
}

impl Query for CreateChatCompletionOperation {
    type Input = CreateChatCompletionInput;
    type Output = ChatCompletion;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::CreateChatCompletion::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let prompt = &input.prompt;
        if prompt.trim().is_empty() || prompt.chars().count() > 2000 {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Spark prompt must contain 1 to 2000 UTF-8 characters",
            );
        }
        let password = match self.passwords.resolve(call) {
            Ok(value)
                if !value.reveal().is_empty() && !value.reveal().contains([' ', '\r', '\n']) =>
            {
                value
            }
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Spark APIPassword is unavailable or invalid",
                );
            }
        };
        let body=serde_json::json!({"model":self.model,"messages":[{"role":"user","content":prompt}],"stream":false,"max_tokens":self.max_output_tokens}).to_string().into_bytes();
        let request = ProviderHttpRequest::new("POST", &self.endpoint)
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
            .header("Authorization", format!("Bearer {}", password.reveal()))
            .body(body);
        let mut response = match self.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, "Spark request failed", 0.0),
        };
        let status = response.status();
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(
                FailureKind::RateLimit,
                "Spark rate limited the request",
                delay,
            );
        }
        if status == 408 || status >= 500 {
            return retry(
                FailureKind::Availability,
                "Spark is temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Spark response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Transport,
                    "Spark response was interrupted",
                    0.0,
                );
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("Spark rejected HTTP {status}"),
            );
        }
        self.decode_completion(&body, delay)
    }
}
impl CreateChatCompletionOperation {
    fn decode_completion(&self, body: &[u8], delay: f64) -> QueryAttempt<ChatCompletion> {
        let Some(mut response) = std::str::from_utf8(body)
            .ok()
            .and_then(provider_fields::decode::<provider_fields::CompletionResponse>)
        else {
            return invalid();
        };
        match response.code {
            None => return invalid(),
            Some(10007 | 11202 | 11203) => {
                return retry(
                    FailureKind::RateLimit,
                    "Spark rate limited generation",
                    delay,
                );
            }
            Some(0) => {}
            Some(code) => {
                return rejected(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    &format!("Spark rejected generation with code {code}"),
                );
            }
        }
        if response.choices.len() != 1 {
            return invalid();
        }
        let message = response.choices.pop().expect("one Spark choice").message;
        let Some(usage) = response.usage else {
            return invalid();
        };
        if message.role != "assistant"
            || message.content.is_empty()
            || message.content.len() > 65536
            || usage.prompt_tokens < 0
            || usage.completion_tokens < 0
            || usage.total_tokens < 0
        {
            return invalid();
        }
        QueryAttempt::branch(
            "completed",
            ChatCompletion {
                content: message.content,
                model: self.model.clone(),
                prompt_tokens: usage.prompt_tokens,
                completion_tokens: usage.completion_tokens,
                total_tokens: usage.total_tokens,
            },
            Receipt::default(),
            None,
        )
    }
}
/// Bind the chat completion query to its branch targets and validate the Step configuration.
pub fn new_create_chat_completion_step<Input>(
    config: QueryStepConfig<Input, CreateChatCompletionOperation>,
) -> Result<QueryStep<Input, CreateChatCompletionOperation>, ValidationError> {
    if config.connection.provider != r"iflytek" {
        return Err(ValidationError::new("Spark connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn invalid() -> QueryAttempt<ChatCompletion> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Spark response",
    )
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ChatCompletion> {
    QueryAttempt::branch(
        branch,
        ChatCompletion::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"iflytek",
            "createChatCompletion",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ChatCompletion> {
    QueryAttempt::retry(
        Failure::new(kind, r"iflytek", "createChatCompletion", message),
        delay,
    )
}
fn parse_timeout(text: &str) -> Option<Duration> {
    let mut parts = text.strip_prefix('+').unwrap_or(text);
    if parts == "0" {
        return Some(Duration::ZERO);
    }
    if parts.is_empty() {
        return None;
    }
    let mut nanos = 0u64;
    while !parts.is_empty() {
        let length = parts
            .bytes()
            .take_while(|b| b.is_ascii_digit() || *b == b'.')
            .count();
        let (digits, tail) = parts.split_at(length);
        let (whole, fraction) = digits.split_once('.').unwrap_or((digits, ""));
        if (whole.is_empty() && fraction.is_empty())
            || !fraction.bytes().all(|b| b.is_ascii_digit())
        {
            return None;
        }
        let (unit, scale) = [
            ("ns", 1u64),
            ("us", 1_000),
            ("µs", 1_000),
            ("μs", 1_000),
            ("ms", 1_000_000),
            ("s", 1_000_000_000),
            ("m", 60_000_000_000),
            ("h", 3_600_000_000_000),
        ]
        .into_iter()
        .find(|(unit, _)| tail.starts_with(unit))?;
        let integer = if whole.is_empty() {
            0
        } else {
            whole.parse::<u64>().ok()?
        };
        let remainder = fraction
            .bytes()
            .rev()
            .fold(0, |n, b| (u64::from(b - b'0') * scale + n) / 10);
        nanos = nanos
            .checked_add(integer.checked_mul(scale)?)?
            .checked_add(remainder)?;
        parts = &tail[unit.len()..];
    }
    (nanos <= i64::MAX as u64).then_some(Duration::from_nanos(nanos))
}
