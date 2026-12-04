// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the WxPusher subscription count from a Dex Query Step.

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

/// The getSubscriberCount query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetSubscriberCountInput {}
/// Aggregate counters returned by the provider.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct SubscriberCountResult {
    /// Number of subscription records. One user can hold multiple subscriptions.
    pub total: i64,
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
            base_url: "https://wxpusher.zjiecode.com".to_owned(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound subscription count query. Construct once and share the HTTP client across calls.
pub struct GetSubscriberCountOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl GetSubscriberCountOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("wxpusher", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("WxPusher connection is missing")?;
        if entry.provider != "wxpusher" {
            return Err("WxPusher project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid WxPusher base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid WxPusher timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid WxPusher response size setting")?
                }
                _ => return Err("unknown WxPusher setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid WxPusher credential fields".into());
                }
                fields
                    .get("app_token")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing WxPusher API token".into())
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
            "https://wxpusher.zjiecode.com",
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
            "https://wxpusher.zjiecode.com"
        } else {
            base_url
        })?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "WxPusher response size limit must be positive",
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

impl Query for GetSubscriberCountOperation {
    type Input = GetSubscriberCountInput;
    type Output = SubscriberCountResult;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSubscriberCount::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid WxPusher API token",
                );
            }
        };
        let encoded = form_urlencoded::byte_serialize(token.reveal().as_bytes())
            .collect::<String>()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let request = ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/api/fun/wxuser/v2?appToken={encoded}&page=1&pageSize=1",
                self.endpoint
            ),
        )
        .header("Accept", "application/json");
        self.read_response(&request)
    }
}
impl GetSubscriberCountOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<SubscriberCountResult> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "WxPusher request failed", 0.0),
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
                "WxPusher temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "WxPusher response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "WxPusher response interrupted",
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
                    400 | 404 | 412 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
                "WxPusher rejected the request",
            );
        }
        decode_usage(&body).unwrap_or_else(invalid)
    }
}
/// Bind the subscription count query to its branch targets and validate the Step configuration.
pub fn new_get_subscriber_count_step<Input>(
    config: QueryStepConfig<Input, GetSubscriberCountOperation>,
) -> Result<QueryStep<Input, GetSubscriberCountOperation>, ValidationError> {
    if config.connection.provider != r"wxpusher" {
        return Err(ValidationError::new(
            "WxPusher connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    key.starts_with("AT_") && key.len() <= 256 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<SubscriberCountResult> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid WxPusher response",
    )
}
fn decode_usage(body: &[u8]) -> Option<QueryAttempt<SubscriberCountResult>> {
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    let code = envelope.integer("code").ok()??;
    let success = envelope.optional::<bool>("success").ok()?;
    let data = envelope
        .optional::<WireFields>("data")
        .ok()?
        .unwrap_or_default();
    let total = data.integer("total").ok()?;
    let page = data.integer("page").ok()?;
    let page_size = data.integer("pagesize").ok()?;
    if code != 1000 {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "WxPusher rejected the subscriber query",
        ));
    }
    if success != Some(true) || page != Some(1) || page_size != Some(1) || !data.contains("records")
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "counted",
        SubscriberCountResult {
            total: total.filter(|n| *n >= 0)?,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<SubscriberCountResult> {
    QueryAttempt::branch(
        branch,
        SubscriberCountResult::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"wxpusher",
            "getSubscriberCount",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<SubscriberCountResult> {
    QueryAttempt::retry(
        Failure::new(kind, r"wxpusher", "getSubscriberCount", message),
        delay,
    )
}
