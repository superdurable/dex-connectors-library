// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the IP138 token usage from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::UsageFields as WireFields;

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

/// The getTokenUsage query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetTokenUsageInput {}
/// Aggregate counters returned by the provider.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct GetTokenUsageOutput {
    /// Requests in the current hour.
    pub current_hour_requests: i64,
    /// Purchased calls per hour.
    pub hourly_allowance: i64,
    /// Package quota reported by iP138.
    pub package_quota: i64,
}
/// Settings for a single provider request.
pub struct Config {
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(10),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound token usage query. Construct once and share the HTTP client across calls.
pub struct GetTokenUsageOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl GetTokenUsageOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("ip138", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("IP138 connection is missing")?;
        if entry.provider != "ip138" {
            return Err("IP138 project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid IP138 timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid IP138 response size setting")?
                }
                _ => return Err("unknown IP138 setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid IP138 credential fields".into());
                }
                fields
                    .get("token")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing IP138 API token".into())
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let http = ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?;
        Self::with_http_client(credentials, http, config.max_response_bytes)
    }

    /// Bind a caller-supplied transport and a response limit of one byte through sixteen MiB.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
            return Err(ValidationError::new(
                "IP138 response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for GetTokenUsageOperation {
    type Input = GetTokenUsageInput;
    type Output = GetTokenUsageOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTokenUsage::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid IP138 API token",
                );
            }
        };
        let encoded = form_urlencoded::byte_serialize(token.reveal().as_bytes())
            .collect::<String>()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let request = ProviderHttpRequest::new(
            "GET",
            format!("https://api.ip138.com/status/?token={encoded}"),
        )
        .header("Accept", "application/json");
        self.read_response(&request)
    }
}
impl GetTokenUsageOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<GetTokenUsageOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "IP138 request failed", 0.0),
        };
        let status = response.status();

        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "IP138 temporarily unavailable",
                delay,
            );
        }
        if status != 200 {
            return rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "IP138 rejected the request",
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "IP138 response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Availability, "IP138 response interrupted", 0.0);
            }
        };
        decode_usage(&body).unwrap_or_else(invalid)
    }
}
/// Bind the token usage query to its branch targets and validate the Step configuration.
pub fn new_get_token_usage_step<Input>(
    config: QueryStepConfig<Input, GetTokenUsageOperation>,
) -> Result<QueryStep<Input, GetTokenUsageOperation>, ValidationError> {
    if config.connection.provider != r"ip138" {
        return Err(ValidationError::new("IP138 connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 1024 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<GetTokenUsageOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid IP138 response",
    )
}
fn decode_usage(body: &[u8]) -> Option<QueryAttempt<GetTokenUsageOutput>> {
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    let ret = envelope.optional::<String>("ret").ok()??;
    let data = envelope
        .optional::<WireFields>("data")
        .ok()?
        .unwrap_or_default();
    let requests = data.integer("reqs").ok()?;
    let allowance = data.integer("hour").ok()?;
    let quota = data.integer("package").ok()?;
    if ret == "err" {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "iP138 rejected the usage request",
        ));
    }
    if ret != "ok" {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        GetTokenUsageOutput {
            current_hour_requests: requests.filter(|n| *n >= 0)?,
            hourly_allowance: allowance.filter(|n| *n >= 0)?,
            package_quota: quota.filter(|n| *n >= 0)?,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetTokenUsageOutput> {
    QueryAttempt::branch(
        branch,
        GetTokenUsageOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"ip138", "getTokenUsage", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetTokenUsageOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"ip138", "getTokenUsage", message),
        delay,
    )
}
