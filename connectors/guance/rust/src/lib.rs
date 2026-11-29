// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Guance dashboard catalog from a Dex Query Step.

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

/// Select one page of dashboards.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDashboardsPageInput {
    /// One-based page index. Zero selects the first page.
    pub page_index: i64,
    /// Dashboard count per page, from one to 100. Zero selects ten.
    pub page_size: i64,
}
/// One page of authorized dashboards.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDashboardsPageOutput {
    /// Identifiers and names in provider order.
    pub dashboards: Vec<DashboardMetadata>,
    /// Total number of matching dashboards.
    pub total_count: i64,
    /// One-based page index returned by Guance.
    pub page_index: i64,
    /// Page size returned by Guance.
    pub page_size: i64,
}
/// Public metadata for one dashboard.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DashboardMetadata {
    /// Stable provider identifier.
    pub uuid: String,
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
/// Bound dashboard query. Construct once and share the HTTP client across calls.
pub struct ListDashboardsPageOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl ListDashboardsPageOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("guance", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Guance connection is missing")?;
        if entry.provider != "guance" {
            return Err("Guance project connection provider differs".into());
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
                            .ok_or("invalid Guance timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Guance response size setting")?
                }
                _ => return Err("unknown Guance setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Guance credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Guance API token".into())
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
                "Guance response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListDashboardsPageOperation {
    type Input = ListDashboardsPageInput;
    type Output = ListDashboardsPageOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDashboardsPage::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let page_index = if input.page_index == 0 {
            1
        } else {
            input.page_index
        };
        let page_size = if input.page_size == 0 {
            10
        } else {
            input.page_size
        };
        if page_index < 1 || !(1..=100).contains(&page_size) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid Guance pagination",
            );
        }
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Guance API token",
                );
            }
        };
        let request=ProviderHttpRequest::new("GET",format!("https://openapi.guance.com/api/v1/dashboards/list?pageIndex={page_index}&pageSize={page_size}")).header("Accept","application/json").header("Df-Api-Key", token.reveal());
        self.read_response(&request, page_index)
    }
}
impl ListDashboardsPageOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        page_index: i64,
    ) -> QueryAttempt<ListDashboardsPageOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Guance request failed", 0.0),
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
                "Guance temporarily unavailable",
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
                "Guance rejected the request",
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Guance response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Guance response interrupted",
                    0.0,
                );
            }
        };
        decode_page(&body, page_index).unwrap_or_else(invalid)
    }
}
/// Bind the dashboard operation to its branch targets and validate the Step configuration.
pub fn new_list_dashboards_page_step<Input>(
    config: QueryStepConfig<Input, ListDashboardsPageOperation>,
) -> Result<QueryStep<Input, ListDashboardsPageOperation>, ValidationError> {
    if config.connection.provider != r"guance" {
        return Err(ValidationError::new(
            "Guance connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 1024 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ListDashboardsPageOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Guance response",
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
            id: fields.optional("uuid")?,
            name: fields.optional("name")?,
        })
    }
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct PageInfo {
    count: i64,
    page_index: i64,
    page_size: i64,
    total_count: i64,
}
impl TryFrom<WireFields> for PageInfo {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            count: fields.optional("count")?.unwrap_or_default(),
            page_index: fields.optional("pageindex")?.unwrap_or_default(),
            page_size: fields.optional("pagesize")?.unwrap_or_default(),
            total_count: fields.optional("totalcount")?.unwrap_or_default(),
        })
    }
}
fn decode_page(body: &[u8], page_index: i64) -> Option<QueryAttempt<ListDashboardsPageOutput>> {
    let fields: WireFields = serde_json::from_slice(body).ok()?;
    let code = fields.optional::<i64>("code").ok()??;
    let success = fields.optional::<bool>("success").ok()??;
    let rows = fields
        .optional::<Vec<Option<ProviderRow>>>("content")
        .ok()?;
    let info = fields.optional::<PageInfo>("pageinfo").ok()?;
    if !success || code != 200 {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Guance rejected the dashboard list",
        ));
    }
    let rows = rows?;
    let info = info?;
    if info.count != rows.len() as i64
        || info.page_index != page_index
        || !(1..=100).contains(&info.page_size)
        || info.total_count < info.count
    {
        return None;
    }
    let mut dashboards = Vec::with_capacity(rows.len());
    for row in rows {
        let row = row?;
        let uuid = row.id?;
        let name = row.name?;
        if uuid.is_empty() || name.is_empty() {
            return None;
        }
        dashboards.push(DashboardMetadata { uuid, name });
    }
    Some(QueryAttempt::branch(
        "listed",
        ListDashboardsPageOutput {
            dashboards,
            total_count: info.total_count,
            page_index,
            page_size: info.page_size,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<ListDashboardsPageOutput> {
    QueryAttempt::branch(
        branch,
        ListDashboardsPageOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"guance", "listDashboardsPage", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListDashboardsPageOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"guance", "listDashboardsPage", message),
        delay,
    )
}
