// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the ZoomEye account quota from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::QuotaFields as WireFields;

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

/// The getAccountQuota query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetAccountQuotaInput {}
/// Subscription and point balances returned by ZoomEye.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct GetAccountQuotaOutput {
    /// Subscription plan name.
    pub plan: String,
    /// Available ordinary points as a decimal string.
    pub general_points: String,
    /// Available entitlement points as a decimal string.
    pub zoomeye_points: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Trusted provider base URL. Blank selects the production endpoint.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.zoomeye.ai".to_owned(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 65536,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound account quota query. Construct once and share the HTTP client across calls.
pub struct GetAccountQuotaOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl GetAccountQuotaOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("zoomeye", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("ZoomEye connection is missing")?;
        if entry.provider != "zoomeye" {
            return Err("ZoomEye project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("Invalid ZoomEye base URL")?.to_owned()
                }
                "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") || value.as_u64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid ZoomEye timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid ZoomEye response size setting")?
                }
                _ => return Err("unknown ZoomEye setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid ZoomEye credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing ZoomEye API key".into())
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
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_base_url(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
        )
    }

    /// Bind a caller-supplied transport and a positive response limit in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        Self::with_base_url(
            credentials,
            http,
            max_response_bytes,
            "https://api.zoomeye.ai",
        )
    }
    /// Bind a trusted provider base URL, injected transport, and positive response size limit in bytes.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        let endpoint = sdk::providerhttp::validate_base_url(if base_url.is_empty() {
            "https://api.zoomeye.ai"
        } else {
            base_url
        })?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "ZoomEye response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            http,
            endpoint,
            max_response_bytes,
        })
    }
}

impl Query for GetAccountQuotaOperation {
    type Input = GetAccountQuotaInput;
    type Output = GetAccountQuotaOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAccountQuota::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid ZoomEye API key",
                );
            }
        };
        let request = ProviderHttpRequest::new("POST", format!("{}/v2/userinfo", self.endpoint))
            .header("Accept", "application/json")
            .header("Api-Key", token.reveal());
        self.read_response(&request)
    }
}
impl GetAccountQuotaOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<GetAccountQuotaOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "ZoomEye request failed", 0.0),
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
                "ZoomEye temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "ZoomEye response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "ZoomEye response interrupted",
                    0.0,
                );
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "ZoomEye rejected the request",
            );
        }
        decode_quota(&body).unwrap_or_else(invalid)
    }
}
/// Bind the account quota query to its branch targets and validate the Step configuration.
pub fn new_get_account_quota_step<Input>(
    config: QueryStepConfig<Input, GetAccountQuotaOperation>,
) -> Result<QueryStep<Input, GetAccountQuotaOperation>, ValidationError> {
    if config.connection.provider != r"zoomeye" {
        return Err(ValidationError::new(
            "ZoomEye connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 512 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<GetAccountQuotaOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid ZoomEye response",
    )
}
fn decode_quota(body: &[u8]) -> Option<QueryAttempt<GetAccountQuotaOutput>> {
    let envelope: WireFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = envelope.integer("code").ok()??;
    let data = envelope
        .optional::<WireFields>("data")
        .ok()?
        .unwrap_or_default();
    let subscription = data
        .optional::<WireFields>("subscription")
        .ok()?
        .unwrap_or_default();
    let plan = subscription
        .optional::<String>("plan")
        .ok()?
        .unwrap_or_default();
    let general_points = subscription
        .optional::<String>("points")
        .ok()?
        .unwrap_or_default();
    let zoomeye_points = subscription
        .optional::<String>("zoomeye_points")
        .ok()?
        .unwrap_or_default();
    if code != 60000 {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "ZoomEye rejected the account request",
        ));
    }
    if plan.is_empty()
        || !has_decimal_points(&general_points)
        || !has_decimal_points(&zoomeye_points)
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "fetched",
        GetAccountQuotaOutput {
            plan,
            general_points,
            zoomeye_points,
        },
        Receipt::default(),
        None,
    ))
}

fn has_decimal_points(points: &str) -> bool {
    (1..=30).contains(&points.len()) && points.bytes().all(|byte| byte.is_ascii_digit())
}

fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetAccountQuotaOutput> {
    QueryAttempt::branch(
        branch,
        GetAccountQuotaOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"zoomeye", "getAccountQuota", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetAccountQuotaOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"zoomeye", "getAccountQuota", message),
        delay,
    )
}
