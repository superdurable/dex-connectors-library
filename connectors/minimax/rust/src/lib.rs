// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the MiniMax Token Plan usage from a Dex Query Step.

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

/// The getTokenPlanRemains query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetTokenPlanRemainsInput {}
/// Usage windows for one MiniMax Token Plan model group.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct TokenPlanModelGroup {
    /// Model group label.
    pub model_name: String,
    /// Reported five-hour remaining percentage, when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub interval_remaining_percent: Option<f64>,
    /// Reported weekly remaining percentage, when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub weekly_remaining_percent: Option<f64>,
    /// Five-hour reset time in Unix milliseconds.
    pub interval_reset_at_millis: i64,
    /// Weekly reset time in Unix milliseconds.
    pub weekly_reset_at_millis: i64,
    /// Raw interval status, when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub interval_status: Option<i64>,
    /// Raw weekly status, when supplied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub weekly_status: Option<i64>,
}

/// Groups returned by the provider in response order.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct GetTokenPlanRemainsOutput {
    /// Usage windows for each group in the subscribed plan.
    pub model_groups: Vec<TokenPlanModelGroup>,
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
            base_url: "https://www.minimaxi.com".to_owned(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 262144,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound Token Plan usage query. Construct once and share the HTTP client across calls.
pub struct GetTokenPlanRemainsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl GetTokenPlanRemainsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("minimax", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("MiniMax connection is missing")?;
        if entry.provider != "minimax" {
            return Err("MiniMax project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("Invalid MiniMax base URL")?.to_owned()
                }
                "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") || value.as_u64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid MiniMax timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid MiniMax response size setting")?
                }
                _ => return Err("unknown MiniMax setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid MiniMax credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing MiniMax Token Plan API key".into())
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
            "https://www.minimaxi.com",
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
            "https://www.minimaxi.com"
        } else {
            base_url
        })?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "MiniMax response size limit must be positive",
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

impl Query for GetTokenPlanRemainsOperation {
    type Input = GetTokenPlanRemainsInput;
    type Output = GetTokenPlanRemainsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTokenPlanRemains::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid MiniMax Token Plan API key",
                );
            }
        };
        let request =
            ProviderHttpRequest::new("GET", format!("{}/v1/token_plan/remains", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()));
        self.read_response(&request)
    }
}
impl GetTokenPlanRemainsOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
    ) -> QueryAttempt<GetTokenPlanRemainsOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "MiniMax request failed", 0.0),
        };
        let status = response.status();

        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if matches!(status, 408 | 429 | 500..) {
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "MiniMax temporarily unavailable",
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
                "MiniMax rejected the request",
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "MiniMax response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "MiniMax response interrupted",
                    0.0,
                );
            }
        };
        decode_plan(&body, delay).unwrap_or_else(invalid)
    }
}
/// Bind the Token Plan usage query to its branch targets and validate the Step configuration.
pub fn new_get_token_plan_remains_step<Input>(
    config: QueryStepConfig<Input, GetTokenPlanRemainsOperation>,
) -> Result<QueryStep<Input, GetTokenPlanRemainsOperation>, ValidationError> {
    if config.connection.provider != r"minimax" {
        return Err(ValidationError::new(
            "MiniMax connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 512 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<GetTokenPlanRemainsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid MiniMax response",
    )
}
fn decode_plan(body: &[u8], delay: f64) -> Option<QueryAttempt<GetTokenPlanRemainsOutput>> {
    let envelope: WireFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let status = envelope.optional::<WireFields>("base_resp").ok()??;
    let code = status.integer("status_code").ok()??;
    let groups = envelope
        .optional::<Vec<Option<WireFields>>>("model_remains")
        .ok()?;
    let mut model_groups = Vec::new();
    if let Some(groups) = groups {
        if code == 0 && groups.len() > 1000 {
            return None;
        }
        let mut seen = std::collections::HashSet::new();
        for group in groups {
            let fields = group.unwrap_or_default();
            let group = TokenPlanModelGroup {
                model_name: fields
                    .optional::<String>("model_name")
                    .ok()?
                    .unwrap_or_default(),
                interval_remaining_percent: fields
                    .optional::<f64>("current_interval_remaining_percent")
                    .ok()?,
                weekly_remaining_percent: fields
                    .optional::<f64>("current_weekly_remaining_percent")
                    .ok()?,
                interval_reset_at_millis: fields.integer("end_time").ok()?.unwrap_or_default(),
                weekly_reset_at_millis: fields.integer("weekly_end_time").ok()?.unwrap_or_default(),
                interval_status: fields.integer("current_interval_status").ok()?,
                weekly_status: fields.integer("current_weekly_status").ok()?,
            };
            if code == 0 {
                if group.model_name.is_empty()
                    || group.model_name.len() > 256
                    || !seen.insert(group.model_name.clone())
                    || group.interval_reset_at_millis < 0
                    || group.weekly_reset_at_millis < 0
                    || [
                        group.interval_remaining_percent,
                        group.weekly_remaining_percent,
                    ]
                    .into_iter()
                    .flatten()
                    .any(|p| !(0.0..=1000.0).contains(&p))
                {
                    return None;
                }
                model_groups.push(group);
            }
        }
    } else if code == 0 {
        return None;
    }
    Some(match code {
        0 => QueryAttempt::branch(
            "fetched",
            GetTokenPlanRemainsOutput { model_groups },
            Receipt::default(),
            None,
        ),
        1002 | 1039 => retry(
            FailureKind::RateLimit,
            "MiniMax rate limited the plan query",
            delay,
        ),
        _ => rejected(
            "providerRejected",
            match code {
                1004 => FailureKind::Authentication,
                1008 => FailureKind::QuotaExhausted,
                _ => FailureKind::ProviderRejection,
            },
            "MiniMax rejected the plan query",
        ),
    })
}

fn rejected(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<GetTokenPlanRemainsOutput> {
    QueryAttempt::branch(
        branch,
        GetTokenPlanRemainsOutput::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"minimax",
            "getTokenPlanRemains",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetTokenPlanRemainsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"minimax", "getTokenPlanRemains", message),
        delay,
    )
}
