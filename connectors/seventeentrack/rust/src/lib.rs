// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the SeventeenTrack shipment list from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::WireFields;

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

/// Select a page of already registered shipments.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListTrackedShipmentsInput {
    /// One-based page number through 100000; zero selects the first page.
    pub page_number: i64,
}
/// A registered shipment and its current provider statuses.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct TrackedShipment {
    /// Registered tracking number.
    pub number: String,
    /// Numeric carrier code.
    pub carrier: i64,
    /// Latest package status.
    pub package_status: String,
    /// Provider tracking status.
    pub tracking_status: String,
}
/// A page of at most 40 registered shipments in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct TrackedShipmentPage {
    /// Page number returned by 17TRACK.
    pub page_number: i64,
    /// Number of matching registered shipments.
    pub total: i64,
    /// Shipment records on this page.
    pub shipments: Vec<TrackedShipment>,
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
            base_url: "https://api.17track.net".to_owned(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound shipment list query. Construct once and share the HTTP client across calls.
pub struct ListTrackedShipmentsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl ListTrackedShipmentsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("seventeentrack", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("SeventeenTrack connection is missing")?;
        if entry.provider != "seventeentrack" {
            return Err("SeventeenTrack project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid SeventeenTrack base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    let nanos = value
                        .as_u64()
                        .filter(|n| *n <= i64::MAX as u64)
                        .ok_or("invalid SeventeenTrack timeout setting")?;
                    if nanos != 0 {
                        config.timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let limit = value
                        .as_u64()
                        .filter(|n| *n <= i64::MAX as u64)
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid SeventeenTrack response size setting")?;
                    if limit != 0 {
                        config.max_response_bytes = limit;
                    }
                }
                _ => return Err("unknown SeventeenTrack setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid SeventeenTrack credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing SeventeenTrack API token".into())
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
        let http = ProviderHttpClient::new(timeout, policy)?;
        Self::with_base_url(credentials, http, limit, &config.base_url)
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
            "https://api.17track.net",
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
            "https://api.17track.net"
        } else {
            base_url
        })?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "SeventeenTrack response size limit must be positive",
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

impl Query for ListTrackedShipmentsOperation {
    type Input = ListTrackedShipmentsInput;
    type Output = TrackedShipmentPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListTrackedShipments::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(0..=100000).contains(&input.page_number) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "17TRACK page number is out of range",
            );
        }
        let page_number = input.page_number.max(1);
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid SeventeenTrack API token",
                );
            }
        };
        let request =
            ProviderHttpRequest::new("POST", format!("{}/track/v2.4/gettracklist", self.endpoint))
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .header("17token", token.reveal())
                .body(serde_json::json!({"page_no":page_number}).to_string());
        self.read_response(&request)
    }
}
impl ListTrackedShipmentsOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<TrackedShipmentPage> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "SeventeenTrack request failed",
                    0.0,
                );
            }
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
                "SeventeenTrack temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "SeventeenTrack response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "SeventeenTrack response interrupted",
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
                "SeventeenTrack rejected the request",
            );
        }
        decode_shipments(&body).unwrap_or_else(invalid)
    }
}
/// Bind the shipment list query to its branch targets and validate the Step configuration.
pub fn new_list_tracked_shipments_step<Input>(
    config: QueryStepConfig<Input, ListTrackedShipmentsOperation>,
) -> Result<QueryStep<Input, ListTrackedShipmentsOperation>, ValidationError> {
    if config.connection.provider != r"seventeentrack" {
        return Err(ValidationError::new(
            "SeventeenTrack connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 2048 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<TrackedShipmentPage> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid SeventeenTrack response",
    )
}
fn decode_shipments(body: &[u8]) -> Option<QueryAttempt<TrackedShipmentPage>> {
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    let code = envelope.integer("code").ok()??;
    let page = envelope.optional::<WireFields>("page").ok()?;
    let data = envelope.optional::<WireFields>("data").ok()?;
    let mut page_number = 0;
    let mut total = 0;
    let mut size = 0;
    if let Some(page) = &page {
        page_number = page.integer("page_no").ok()?.unwrap_or_default();
        size = page.integer("page_size").ok()?.unwrap_or_default();
        total = page.integer("data_total").ok()?.unwrap_or_default();
    }
    let data = data.unwrap_or_default();
    let errors = data
        .optional::<Vec<serde_json::Value>>("errors")
        .ok()?
        .unwrap_or_default();
    let accepted = data.optional::<Vec<Option<WireFields>>>("accepted").ok()?;
    let mut shipments = Vec::new();
    if let Some(rows) = &accepted {
        for row in rows {
            let shipment = match row {
                Some(fields) => TrackedShipment {
                    number: fields.optional("number").ok()?.unwrap_or_default(),
                    carrier: fields.integer("carrier").ok()?.unwrap_or_default(),
                    package_status: fields.optional("package_status").ok()?.unwrap_or_default(),
                    tracking_status: fields.optional("tracking_status").ok()?.unwrap_or_default(),
                },
                None => TrackedShipment::default(),
            };
            shipments.push(shipment);
        }
    }
    if code != 0 || !errors.is_empty() {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "17TRACK rejected the shipment query",
        ));
    }
    if page.is_none()
        || page_number < 0
        || total < 0
        || size > 40
        || accepted.is_none()
        || shipments.len() > 40
        || shipments
            .iter()
            .any(|row| row.number.is_empty() || row.carrier <= 0)
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "listed",
        TrackedShipmentPage {
            page_number,
            total,
            shipments,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<TrackedShipmentPage> {
    QueryAttempt::branch(
        branch,
        TrackedShipmentPage::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"seventeentrack",
            "listTrackedShipments",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<TrackedShipmentPage> {
    QueryAttempt::retry(
        Failure::new(kind, r"seventeentrack", "listTrackedShipments", message),
        delay,
    )
}
