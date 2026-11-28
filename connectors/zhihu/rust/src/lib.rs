// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Zhihu account quota from a Dex Query Step.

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

/// The listQuotas query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ListQuotasInput {}
/// Daily allocation and usage for one enabled API.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Quota {
    /// Provider API category identifier.
    pub api_id: String,
    /// Provider API category name.
    pub api_name: String,
    /// Allocated requests for the current natural day.
    pub total_quota: i64,
    /// Consumed requests for the current natural day.
    pub total_used: i64,
    /// Remaining requests for the current natural day.
    pub remaining_quota: i64,
}

/// API quotas in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct QuotaPage {
    /// Daily quotas of the visible APIs. Empty for an account without allocations.
    pub quotas: Vec<Quota>,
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
            base_url: "https://developer.zhihu.com".to_owned(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound account quota query. Construct once and share the HTTP client across calls.
pub struct ListQuotasOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    max_response_bytes: usize,
}

impl ListQuotasOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("zhihu", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Zhihu connection is missing")?;
        if entry.provider != "zhihu" {
            return Err("Zhihu project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("Invalid Zhihu base URL")?.to_owned()
                }
                "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") || value.as_u64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Zhihu timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Zhihu response size setting")?
                }
                _ => return Err("unknown Zhihu setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Zhihu credential fields".into());
                }
                fields
                    .get("access_secret")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Zhihu Access Secret".into())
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
            "https://developer.zhihu.com",
        )
    }
    /// Bind a trusted provider base URL, injected transport, and positive response size limit in bytes.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        Self::with_clock(
            credentials,
            http,
            max_response_bytes,
            base_url,
            Arc::new(SystemTime::now),
        )
    }

    /// Bind an HTTP client and a clock for Unix request timestamps and Retry-After dates.
    pub fn with_clock(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        let endpoint = sdk::providerhttp::validate_base_url(if base_url.is_empty() {
            "https://developer.zhihu.com"
        } else {
            base_url
        })?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Zhihu response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            http,
            endpoint,
            clock,
            max_response_bytes,
        })
    }
}

impl Query for ListQuotasOperation {
    type Input = ListQuotasInput;
    type Output = QuotaPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListQuotas::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Zhihu Access Secret",
                );
            }
        };
        let request = ProviderHttpRequest::new("GET", format!("{}/api/v1/quota", self.endpoint))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {}", token.reveal()))
            .header(
                "X-Request-Timestamp",
                unix_seconds((self.clock)()).to_string(),
            );
        self.read_response(&request)
    }
}
impl ListQuotasOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<QuotaPage> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Zhihu request failed", 0.0),
        };
        let status = response.status();

        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        if matches!(status, 408 | 429 | 500..) {
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Zhihu temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Zhihu response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Availability, "Zhihu response interrupted", 0.0);
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    400 | 404 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
                "Zhihu rejected the request",
            );
        }
        decode_quota(&body, delay).unwrap_or_else(invalid)
    }
}
/// Bind the account quota query to its branch targets and validate the Step configuration.
pub fn new_list_quotas_step<Input>(
    config: QueryStepConfig<Input, ListQuotasOperation>,
) -> Result<QueryStep<Input, ListQuotasOperation>, ValidationError> {
    if config.connection.provider != r"zhihu" {
        return Err(ValidationError::new("Zhihu connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 2048 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<QuotaPage> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Zhihu response",
    )
}
fn unix_seconds(time: SystemTime) -> i128 {
    match time.duration_since(SystemTime::UNIX_EPOCH) {
        Ok(elapsed) => i128::from(elapsed.as_secs()),
        Err(before) => {
            -i128::from(before.duration().as_secs())
                - i128::from(before.duration().subsec_nanos() != 0)
        }
    }
}

fn decode_quota(body: &[u8], delay: f64) -> Option<QueryAttempt<QuotaPage>> {
    let envelope: WireFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = envelope.integer("code").ok()??;
    let items = envelope.optional::<Vec<Option<WireFields>>>("data").ok()?;
    let mut quotas = Vec::new();
    if let Some(items) = items {
        if code == 0 && items.len() > 100 {
            return None;
        }
        for item in items {
            let fields = item.unwrap_or_default();
            let api_id = fields.optional::<String>("apiid").ok()?.unwrap_or_default();
            let api_name = fields
                .optional::<String>("apiname")
                .ok()?
                .unwrap_or_default();
            let total_quota = fields.integer("totalquota").ok()?;
            let total_used = fields.integer("totalused").ok()?;
            let remaining_quota = fields.integer("remainingquota").ok()?;
            if code == 0 {
                if api_id.is_empty() || api_name.is_empty() {
                    return None;
                }
                quotas.push(Quota {
                    api_id,
                    api_name,
                    total_quota: total_quota.filter(|n| *n >= 0)?,
                    total_used: total_used.filter(|n| *n >= 0)?,
                    remaining_quota: remaining_quota.filter(|n| *n >= 0)?,
                });
            }
        }
    } else if code == 0 {
        return None;
    }
    Some(match code {
        0 => QueryAttempt::branch("listed", QuotaPage { quotas }, Receipt::default(), None),
        30001 => retry(
            FailureKind::RateLimit,
            "Zhihu rate limited the quota request",
            delay,
        ),
        90001 => retry(
            FailureKind::Availability,
            "Zhihu quota data is temporarily unavailable",
            delay,
        ),
        _ => rejected(
            "providerRejected",
            match code {
                20001 => FailureKind::Authentication,
                10001 => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            },
            "Zhihu rejected the quota request",
        ),
    })
}

fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<QuotaPage> {
    QueryAttempt::branch(
        branch,
        QuotaPage::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"zhihu", "listQuotas", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<QuotaPage> {
    QueryAttempt::retry(Failure::new(kind, r"zhihu", "listQuotas", message), delay)
}
