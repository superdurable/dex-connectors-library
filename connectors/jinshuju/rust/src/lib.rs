// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Jinshuju form catalog from a Dex Query Step.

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

/// Select form metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListFormsPageInput {
    /// next is the opaque cursor returned by the previous page; blank starts at the first page.
    pub next: String,
}
/// Public form list from Jinshuju.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListFormsPageOutput {
    /// total is the number of accessible forms.
    pub total: i64,
    /// count is the number of forms in this page.
    pub count: i64,
    /// forms are the accessible forms in this page.
    pub forms: Vec<FormMetadata>,
    /// next is the opaque cursor for the next page; blank means no next page.
    pub next: String,
}
/// One form visible to the connection.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FormMetadata {
    /// name is the form's display name.
    pub name: String,
    /// token is the form identifier used by other Jinshuju API paths.
    pub token: String,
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
/// Bound form query. Construct once and share the HTTP client across calls.
pub struct ListFormsPageOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl ListFormsPageOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("jinshuju", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Jinshuju connection is missing")?;
        if entry.provider != "jinshuju" {
            return Err("Jinshuju project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes"
                    if value.is_null()
                        || value.as_i64() == Some(0)
                        || value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Jinshuju timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Jinshuju response size setting")?
                }
                _ => return Err("unknown Jinshuju setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Jinshuju credential fields".into());
                }
                fields
                    .get("access_token")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Jinshuju API token".into())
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
        let mut config = config;
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let http = ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?;
        Self::with_http_client(credentials, http, config.max_response_bytes)
    }
    /// Supply a caller-owned HTTP transport and a positive response limit in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
            return Err(ValidationError::new(
                "Jinshuju response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListFormsPageOperation {
    type Input = ListFormsPageInput;
    type Output = ListFormsPageOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListFormsPage::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_cursor(&input.next) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid Jinshuju page cursor",
            );
        }
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Jinshuju API token",
                );
            }
        };
        let mut url = String::from("https://jinshuju.net/api/v1/forms");
        if !input.next.is_empty() {
            url.push_str("?next=");
            url.push_str(
                &form_urlencoded::byte_serialize(input.next.as_bytes())
                    .collect::<String>()
                    .replace('*', "%2A")
                    .replace("%7E", "~"),
            );
        }
        let request = ProviderHttpRequest::new("GET", url)
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {}", token.reveal()));
        self.read_response(&request, &token)
    }
}
impl ListFormsPageOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        credentials: &Credentials,
    ) -> QueryAttempt<ListFormsPageOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Jinshuju request failed", 0.0),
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
                "Jinshuju temporarily unavailable",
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
                "Jinshuju rejected the request",
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Jinshuju response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Jinshuju response interrupted",
                    0.0,
                );
            }
        };
        decode_forms(&body, credentials).unwrap_or_else(invalid)
    }
}
/// Bind the form operation to its branch targets and validate the Step configuration.
pub fn new_list_forms_page_step<Input>(
    config: QueryStepConfig<Input, ListFormsPageOperation>,
) -> Result<QueryStep<Input, ListFormsPageOperation>, ValidationError> {
    if config.connection.provider != r"jinshuju" {
        return Err(ValidationError::new(
            "Jinshuju connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_cursor(value: &str) -> bool {
    value.len() <= 256 && value.bytes().all(|b| (33..=126).contains(&b))
}
fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 1024 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ListFormsPageOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Jinshuju response",
    )
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct WireItem {
    name: Option<String>,
    token: Option<String>,
}
impl TryFrom<WireFields> for WireItem {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            name: fields.optional("name")?,
            token: fields.optional("token")?,
        })
    }
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct DirectoryResponse {
    total: Option<i64>,
    count: Option<i64>,
    next: Option<String>,
    items: Option<Vec<Option<WireItem>>>,
}
impl TryFrom<WireFields> for DirectoryResponse {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            total: fields.optional("total")?,
            count: fields.optional("count")?,
            next: fields.optional("next")?,
            items: fields.optional("data")?,
        })
    }
}
fn decode_forms(
    body: &[u8],
    credentials: &Credentials,
) -> Option<QueryAttempt<ListFormsPageOutput>> {
    let page: DirectoryResponse = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let total = page.total?;
    let count = page.count?;
    let next = page.next.unwrap_or_default();
    let items = page.items?;
    if !(0..=50).contains(&count)
        || total < count
        || items.len() != count as usize
        || !valid_cursor(&next)
    {
        return None;
    }
    let mut forms = Vec::with_capacity(items.len());
    for row in items {
        let row = row?;
        let name = row.name?;
        let token = row.token?;
        if name.is_empty() || token.is_empty() {
            return None;
        }
        forms.push(FormMetadata { name, token });
    }
    if forms.iter().any(|record| {
        record.name.contains(credentials.reveal()) || record.token.contains(credentials.reveal())
    }) || next.contains(credentials.reveal())
    {
        return Some(rejected(
            "defect",
            FailureKind::Authentication,
            "Jinshuju returned a connection credential",
        ));
    }
    Some(QueryAttempt::branch(
        "listed",
        ListFormsPageOutput {
            forms,
            total,
            count,
            next,
        },
        Receipt::default(),
        None,
    ))
}

fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListFormsPageOutput> {
    QueryAttempt::branch(
        branch,
        ListFormsPageOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"jinshuju", "listFormsPage", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListFormsPageOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"jinshuju", "listFormsPage", message),
        delay,
    )
}
