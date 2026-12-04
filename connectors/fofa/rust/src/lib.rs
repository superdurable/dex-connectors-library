// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Query FOFA for the first page of public inventory for one exact DNS domain.

#[rustfmt::skip]
mod generated_definitions;

use base64::{Engine as _, engine::general_purpose::STANDARD};
use dex_connectors_sdk as sdk;
use sdk::projectconfig::{ConnectionKey, LoadedProject, ProjectCredentialProvider};
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, SecretString, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::{
    net::IpAddr,
    sync::Arc,
    time::{Duration, SystemTime},
};

const ENDPOINT: &str = "https://fofa.info/api/v1/search/all";
const OPERATION: &str = "searchDomainAssets";
const MAXIMUM_BODY: usize = 16 << 20;

/// Bound for a FOFA request and successful response.
pub struct Config {
    /// Per-request timeout. Zero selects 15 seconds.
    pub timeout: Duration,
    /// Maximum successful response bytes. Zero selects 1 MiB.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}

/// A FOFA connection that resolves the API Key for each call.
pub struct Client {
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

/// A lowercase ASCII DNS domain without a scheme or wildcard.
#[derive(Clone, Debug, Deserialize, Serialize)]
pub struct SearchDomainAssetsInput {
    /// Domain matched exactly by the provider.
    pub domain: String,
}

/// An indexed public host address and port.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct DomainAsset {
    /// Indexed hostname or URL.
    pub host: String,
    /// Textual IPv4 or IPv6 address.
    pub ip_address: String,
    /// Port from 1 to 65535.
    pub port: u16,
}

/// Provider-reported total and up to five assets from the first page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
pub struct SearchDomainAssetsOutput {
    /// Total matches reported by FOFA.
    pub total: i64,
    /// Assets on the first page, in provider order.
    pub assets: Vec<DomainAsset>,
}

impl Client {
    /// Construct the public HTTPS connection with a redirect-safe transport.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        let timeout = if config.timeout.is_zero() {
            Config::default().timeout
        } else {
            config.timeout
        };
        let http = ProviderHttpClient::new(timeout, AddressPolicy::PublicHttps)?;
        Self::with_http_client(config.max_response_bytes, credentials, http)
    }

    /// Bind an HTTP transport to the fixed FOFA endpoint. Injected transports must disable redirects.
    pub fn with_http_client(
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes > MAXIMUM_BODY {
            return Err(ValidationError::new("FOFA response limit exceeds 16 MiB"));
        }
        let max_response_bytes = if max_response_bytes == 0 {
            Config::default().max_response_bytes
        } else {
            max_response_bytes
        };
        Ok(Self {
            credentials,
            http,
            max_response_bytes,
        })
    }

    /// Open the named FOFA connection and resolve its API Key from project credential storage.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("fofa", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("FOFA connection is missing")?;
        if entry.provider != "fofa" {
            return Err("FOFA connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.is_null() || value.as_str() == Some("") => {
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .and_then(|nanos| u64::try_from(nanos).ok())
                        .ok_or("Invalid FOFA timeout")?;
                    config.timeout = Duration::from_nanos(nanos);
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|size| usize::try_from(size).ok())
                        .ok_or("Invalid FOFA response limit")?;
                }
                _ => return Err("Unknown FOFA connection setting".into()),
            }
        }
        let credentials = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid FOFA credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("apiKey")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing FOFA API Key")?,
                ))
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Bind the exact-domain search Query.
    pub fn search_domain_assets(self: &Arc<Self>) -> SearchDomainAssetsOperation {
        SearchDomainAssetsOperation(self.clone())
    }
}

/// Read-only exact-domain search. A provider call may consume F-points.
pub struct SearchDomainAssetsOperation(Arc<Client>);

/// Build a Step for a named FOFA connection using the manifest retry policy.
pub fn new_search_domain_assets_step<Input>(
    config: QueryStepConfig<Input, SearchDomainAssetsOperation>,
) -> Result<QueryStep<Input, SearchDomainAssetsOperation>, ValidationError> {
    if config.connection.provider != "fofa" {
        return Err(ValidationError::new("FOFA connection provider differs"));
    }
    QueryStep::new(config)
}

type Attempt = QueryAttempt<SearchDomainAssetsOutput>;

impl Query for SearchDomainAssetsOperation {
    type Input = SearchDomainAssetsInput;
    type Output = SearchDomainAssetsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchDomainAssets::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> Attempt {
        if !valid_domain(&input.domain) {
            return branch(
                "defect",
                FailureKind::Validation,
                "FOFA domain must be a valid DNS name",
            );
        }
        let Ok(key) = self.0.credentials.resolve(call) else {
            return branch(
                "defect",
                FailureKind::Authentication,
                "FOFA API Key is unavailable or invalid",
            );
        };
        let key = key.reveal();
        if key.is_empty() || key.len() > 1024 || !key.bytes().all(|byte| (33..=126).contains(&byte))
        {
            return branch(
                "defect",
                FailureKind::Authentication,
                "FOFA API Key is unavailable or invalid",
            );
        }
        let query = STANDARD.encode(format!("domain=\"{}\"", input.domain));
        let parameters = form_urlencoded::Serializer::new(String::new())
            .append_pair("fields", "host,ip,port")
            .append_pair("key", key)
            .append_pair("page", "1")
            .append_pair("qbase64", &query)
            .append_pair("r_type", "json")
            .append_pair("size", "5")
            .finish();
        let request = ProviderHttpRequest::new("GET", format!("{ENDPOINT}?{parameters}"))
            .header("Accept", "application/json");
        let Ok(mut response) = self.0.http.send_traced(&request) else {
            return retry(FailureKind::Availability, "FOFA search request failed", 0.0);
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or_default(),
            SystemTime::now(),
        );
        match response.status() {
            200 => {}
            429 => return retry(FailureKind::RateLimit, "FOFA rate limited search", delay),
            408 | 500.. => {
                return retry(
                    FailureKind::Availability,
                    "FOFA search service is temporarily unavailable",
                    delay,
                );
            }
            status => {
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return branch(
                    "providerRejected",
                    kind,
                    &format!("FOFA rejected search with HTTP {status}"),
                );
            }
        }
        match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => decode(&body, key),
            Err(ProviderHttpError::BodyTooLarge(_)) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "FOFA response exceeded the configured limit",
            ),
            Err(_) => retry(
                FailureKind::Availability,
                "FOFA response was interrupted",
                0.0,
            ),
        }
    }
}

#[derive(Deserialize)]
struct SearchResponse {
    error: bool,
    #[serde(rename = "errmsg")]
    _error_message: Option<String>,
    size: Option<i64>,
    results: Option<Vec<Option<Vec<Option<String>>>>>,
}

fn decode(body: &[u8], secret: &str) -> Attempt {
    let invalid = || {
        branch(
            "invalidResponse",
            FailureKind::Protocol,
            "FOFA returned invalid search data",
        )
    };
    let Ok(wire) = serde_json::from_slice::<SearchResponse>(body) else {
        return invalid();
    };
    if wire.error {
        return branch(
            "providerRejected",
            FailureKind::ProviderRejection,
            "FOFA rejected the search",
        );
    }
    let (Some(total), Some(results)) = (wire.size, wire.results) else {
        return invalid();
    };
    if total < 0 || results.len() > 5 {
        return invalid();
    }
    let mut assets = Vec::with_capacity(results.len());
    for row in results {
        let Some([Some(host), Some(ip), Some(port)]) =
            row.and_then(|row| <[_; 3]>::try_from(row).ok())
        else {
            return invalid();
        };
        if host.is_empty()
            || host.len() > 2048
            || host.contains(secret)
            || ip.contains(secret)
            || ip.parse::<IpAddr>().is_err()
        {
            return invalid();
        }
        let Ok(port) = port.parse::<u16>() else {
            return invalid();
        };
        if port == 0 {
            return invalid();
        }
        assets.push(DomainAsset {
            host,
            ip_address: ip,
            port,
        });
    }
    QueryAttempt::branch(
        "found",
        SearchDomainAssetsOutput { total, assets },
        Receipt::default(),
        None,
    )
}

fn valid_domain(domain: &str) -> bool {
    domain.len() <= 253
        && domain.contains('.')
        && domain.split('.').all(|label| {
            !label.is_empty()
                && label.len() <= 63
                && !label.starts_with('-')
                && !label.ends_with('-')
                && label
                    .bytes()
                    .all(|byte| byte.is_ascii_lowercase() || byte.is_ascii_digit() || byte == b'-')
        })
}

fn branch(branch: &str, kind: FailureKind, message: &str) -> Attempt {
    QueryAttempt::branch(
        branch,
        SearchDomainAssetsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "fofa", OPERATION, message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> Attempt {
    QueryAttempt::retry(Failure::new(kind, "fofa", OPERATION, message), delay)
}
