// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Jiandaoyun app catalog from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::BalanceFields as WireFields;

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

/// Select one page of apps.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListAppsPageInput {
    /// Number of applications to skip.
    pub skip: i64,
    /// Page size, from one to 100. Zero selects 100.
    pub limit: i64,
}
/// One page of authorized apps.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListAppsPageOutput {
    /// Identifiers and names in provider order.
    pub apps: Vec<AppMetadata>,
    /// Offset for the next full page, or zero after a partial page.
    pub next_skip: i64,
}
/// Public metadata for one app.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AppMetadata {
    /// Stable provider identifier.
    pub id: String,
    /// Display name.
    pub name: String,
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
/// Bound app query. Construct once and share the HTTP client across calls.
pub struct ListAppsPageOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl ListAppsPageOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("fanruan", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Jiandaoyun connection is missing")?;
        if entry.provider != "fanruan" {
            return Err("Jiandaoyun project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Jiandaoyun timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Jiandaoyun response size setting")?
                }
                _ => return Err("unknown Jiandaoyun setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Jiandaoyun credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Jiandaoyun API token".into())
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
        let defaults = Config::default();
        let timeout = if config.timeout.is_zero() {
            defaults.timeout
        } else {
            config.timeout
        };
        let limit = if config.max_response_bytes == 0 {
            defaults.max_response_bytes
        } else {
            config.max_response_bytes
        };
        let http = ProviderHttpClient::new(timeout, AddressPolicy::PublicHttps)?;
        Self::with_http_client(credentials, http, limit)
    }
    /// Supply a caller-owned HTTP transport and a positive response limit in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
            return Err(ValidationError::new(
                "Jiandaoyun response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListAppsPageOperation {
    type Input = ListAppsPageInput;
    type Output = ListAppsPageOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAppsPage::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let limit = if input.limit == 0 { 100 } else { input.limit };
        if !(0..=i64::MAX - 100).contains(&input.skip) || !(1..=100).contains(&limit) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid Jiandaoyun pagination",
            );
        }
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Jiandaoyun API token",
                );
            }
        };
        let request =
            ProviderHttpRequest::new("POST", "https://api.jiandaoyun.com/api/v5/app/list")
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()))
                .header("Content-Type", "application/json")
                .body(format!(r#"{{"limit":{limit},"skip":{}}}"#, input.skip));
        self.read_response(&request, input.skip, limit)
    }
}
impl ListAppsPageOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        skip: i64,
        limit: i64,
    ) -> QueryAttempt<ListAppsPageOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Jiandaoyun request failed", 0.0),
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
                "Jiandaoyun temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Jiandaoyun response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Jiandaoyun response interrupted",
                    0.0,
                );
            }
        };
        if status == 400
            && serde_json::from_slice::<WireFields>(&body)
                .ok()
                .and_then(|fields| fields.optional::<i64>("code").ok().flatten())
                == Some(8303)
        {
            return retry(
                FailureKind::RateLimit,
                "Jiandaoyun rate limited the app list",
                parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                ),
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
                "Jiandaoyun rejected the request",
            );
        }
        decode_page(&body, skip, limit).unwrap_or_else(invalid)
    }
}
/// Bind the app operation to its branch targets and validate the Step configuration.
pub fn new_list_apps_page_step<Input>(
    config: QueryStepConfig<Input, ListAppsPageOperation>,
) -> Result<QueryStep<Input, ListAppsPageOperation>, ValidationError> {
    if config.connection.provider != r"fanruan" {
        return Err(ValidationError::new(
            "Jiandaoyun connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 1024 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ListAppsPageOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Jiandaoyun response",
    )
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct ProviderRow {
    id: Option<String>,
    name: Option<String>,
}
impl TryFrom<WireFields> for ProviderRow {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            id: fields.optional("app_id")?,
            name: fields.optional("name")?,
        })
    }
}
fn decode_page(body: &[u8], skip: i64, limit: i64) -> Option<QueryAttempt<ListAppsPageOutput>> {
    let fields: WireFields = serde_json::from_slice(body).ok()?;
    let rows = fields.optional::<Vec<Option<ProviderRow>>>("apps").ok()??;
    let mut apps = Vec::with_capacity(rows.len());
    for row in rows {
        let row = row?;
        let id = row.id?;
        let name = row.name?;
        if id.is_empty() || name.is_empty() {
            return None;
        }
        apps.push(AppMetadata { id, name });
    }
    let next_skip = if apps.len() == limit as usize {
        skip + limit
    } else {
        0
    };
    Some(QueryAttempt::branch(
        "listed",
        ListAppsPageOutput { apps, next_skip },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListAppsPageOutput> {
    QueryAttempt::branch(
        branch,
        ListAppsPageOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"fanruan", "listAppsPage", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListAppsPageOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"fanruan", "listAppsPage", message),
        delay,
    )
}
