// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the FiftyOneTracking shipment overview from a Dex Query Step.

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

/// The getShipmentStatusCounts query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct GetShipmentStatusCountsInput {}
/// Aggregate counters returned by the provider.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ShipmentStatusCounts {
    /// Parcels awaiting their first lookup.
    pub pending: i64,
    /// Parcels without a carrier result.
    pub not_found: i64,
    /// Parcels in transit.
    pub in_transit: i64,
    /// Parcels ready for pickup.
    pub pickup: i64,
    /// Delivered parcels.
    pub delivered: i64,
    /// Parcels beyond the tracking window.
    pub expired: i64,
    /// Parcels whose delivery attempt failed.
    pub undelivered: i64,
    /// Parcels with an exceptional delivery status.
    pub exception: i64,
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
            base_url: "https://api.51tracking.com".to_owned(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound shipment overview query. Construct once and share the HTTP client across calls.
pub struct GetShipmentStatusCountsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl GetShipmentStatusCountsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("fiftyonetracking", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("FiftyOneTracking connection is missing")?;
        if entry.provider != "fiftyonetracking" {
            return Err("FiftyOneTracking project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid FiftyOneTracking base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid FiftyOneTracking timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid FiftyOneTracking response size setting")?
                }
                _ => return Err("unknown FiftyOneTracking setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid FiftyOneTracking credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing FiftyOneTracking API token".into())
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
            "https://api.51tracking.com",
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
            "https://api.51tracking.com"
        } else {
            base_url
        })?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "FiftyOneTracking response size limit must be positive",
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

impl Query for GetShipmentStatusCountsOperation {
    type Input = GetShipmentStatusCountsInput;
    type Output = ShipmentStatusCounts;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetShipmentStatusCounts::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid FiftyOneTracking API token",
                );
            }
        };
        let request =
            ProviderHttpRequest::new("GET", format!("{}/v3/trackings/status", self.endpoint))
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .header("Tracking-Api-Key", token.reveal());
        self.read_response(&request)
    }
}
impl GetShipmentStatusCountsOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<ShipmentStatusCounts> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "FiftyOneTracking request failed",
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
                "FiftyOneTracking temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "FiftyOneTracking response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "FiftyOneTracking response interrupted",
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
                "FiftyOneTracking rejected the request",
            );
        }
        decode_counts(&body).unwrap_or_else(invalid)
    }
}
/// Bind the shipment overview query to its branch targets and validate the Step configuration.
pub fn new_get_shipment_status_counts_step<Input>(
    config: QueryStepConfig<Input, GetShipmentStatusCountsOperation>,
) -> Result<QueryStep<Input, GetShipmentStatusCountsOperation>, ValidationError> {
    if config.connection.provider != r"fiftyonetracking" {
        return Err(ValidationError::new(
            "FiftyOneTracking connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 2048 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ShipmentStatusCounts> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid FiftyOneTracking response",
    )
}
fn decode_counts(body: &[u8]) -> Option<QueryAttempt<ShipmentStatusCounts>> {
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    let code = envelope.integer("code").ok()??;
    let data = envelope
        .optional::<WireFields>("data")
        .ok()?
        .unwrap_or_default();
    let pending = data.integer("pending").ok()?;
    let not_found = data.integer("notfound").ok()?;
    let in_transit = data.integer("transit").ok()?;
    let pickup = data.integer("pickup").ok()?;
    let delivered = data.integer("delivered").ok()?;
    let expired = data.integer("expired").ok()?;
    let undelivered = data.integer("undelivered").ok()?;
    let exception = data.integer("exception").ok()?;
    if code != 200 {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "51Tracking rejected the status query",
        ));
    }
    let counts = ShipmentStatusCounts {
        pending: pending.filter(|n| *n >= 0)?,
        not_found: not_found.filter(|n| *n >= 0)?,
        in_transit: in_transit.filter(|n| *n >= 0)?,
        pickup: pickup.filter(|n| *n >= 0)?,
        delivered: delivered.filter(|n| *n >= 0)?,
        expired: expired.filter(|n| *n >= 0)?,
        undelivered: undelivered.filter(|n| *n >= 0)?,
        exception: exception.filter(|n| *n >= 0)?,
    };
    Some(QueryAttempt::branch(
        "counted",
        counts,
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ShipmentStatusCounts> {
    QueryAttempt::branch(
        branch,
        ShipmentStatusCounts::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"fiftyonetracking",
            "getShipmentStatusCounts",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ShipmentStatusCounts> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            r"fiftyonetracking",
            "getShipmentStatusCounts",
            message,
        ),
        delay,
    )
}
