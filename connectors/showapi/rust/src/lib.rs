// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the ShowAPI weather area codes from a Dex Query Step.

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

/// Place name to look up in the weather area directory.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct LookupAreaCodesInput {
    /// Trimmed place name, limited to 100 Unicode characters.
    pub area: String,
}
/// Up to 100 weather regions returned in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct AreaCodeMatches {
    /// Weather regions matching the requested name.
    pub matches: Vec<AreaCodeMatch>,
}
/// One region usable in a subsequent forecast request.
#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct AreaCodeMatch {
    /// Province name, empty when omitted by the provider.
    pub province: String,
    /// Matching city or district name.
    pub area: String,
    /// Weather region identifier.
    pub area_code: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Base URL for the ShowAPI weather service.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://route.showapi.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// ShowAPI AppKey resolved on each request.
pub type Credentials = SecretString;
/// Bound area lookup. Construct once and share the HTTP client across calls.
pub struct LookupAreaCodesOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl LookupAreaCodesOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("showapi", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("ShowAPI connection is missing")?;
        if entry.provider != "showapi" {
            return Err("ShowAPI project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid ShowAPI API URL setting")?
                        .into()
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid ShowAPI timeout")?;
                    if nanos > 0 {
                        config.timeout = Duration::from_nanos(nanos as u64);
                    }
                }
                "maxResponseBytes" => {
                    let bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid ShowAPI response size")?;
                    if bytes > 0 {
                        config.max_response_bytes = bytes;
                    }
                }
                _ => return Err("unknown ShowAPI setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid ShowAPI credential fields".into());
                }
                fields
                    .get("app_key")
                    .and_then(serde_json::Value::as_str)
                    .map(SecretString::new)
                    .ok_or_else(|| "Missing ShowAPI AppKey".into())
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config
            .base_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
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

    /// Bind a ShowAPI base URL, transport and positive response limit in bytes.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        let endpoint = sdk::providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "ShowAPI response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            endpoint,
            http,
            max_response_bytes,
        })
    }
}

impl Query for LookupAreaCodesOperation {
    type Input = LookupAreaCodesInput;
    type Output = AreaCodeMatches;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::LookupAreaCodes::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let area = input.area.trim();
        if area.is_empty() || area.chars().count() > 100 || area.contains(['\r', '\n']) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid ShowAPI place name",
            );
        }
        let key = match self.credentials.resolve(call) {
            Ok(key) if valid_key(key.reveal()) => key,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "ShowAPI AppKey is unavailable or invalid",
                );
            }
        };
        let query = form_field("appKey", key.reveal());
        let request = ProviderHttpRequest::new("POST", format!("{}/9-3?{query}", self.endpoint))
            .header("Accept", "application/json")
            .header("Content-Type", "application/x-www-form-urlencoded")
            .body(form_field("area", area).into_bytes());
        let body = match self.send(&request) {
            Ok(bytes) => bytes,
            Err(attempt) => return *attempt,
        };
        read_matches(&body).unwrap_or_else(invalid)
    }
}
impl LookupAreaCodesOperation {
    fn send(
        &self,
        request: &ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<AreaCodeMatches>>> {
        let mut response = self.http.send_traced(request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "ShowAPI request failed",
                0.0,
            ))
        })?;
        let status = response.status();
        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            let kind = if status == 429 {
                FailureKind::RateLimit
            } else {
                FailureKind::Availability
            };
            return Err(Box::new(retry(
                kind,
                "ShowAPI temporarily unavailable",
                delay,
            )));
        }
        let body = read_bounded_body(&mut response, self.max_response_bytes).map_err(|error| {
            Box::new(match error {
                ProviderHttpError::BodyTooLarge(_) => rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "ShowAPI response exceeded the configured limit",
                ),
                _ => retry(
                    FailureKind::Availability,
                    "ShowAPI response was interrupted",
                    0.0,
                ),
            })
        })?;
        if status != 200 {
            return Err(Box::new(rejected(
                "providerRejected",
                match status {
                    400 | 404 => FailureKind::Validation,
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "ShowAPI rejected the request",
            )));
        }
        Ok(body)
    }
}
/// Bind the area lookup to its branch targets and validate the Step configuration.
pub fn new_lookup_area_codes_step<Input>(
    config: QueryStepConfig<Input, LookupAreaCodesOperation>,
) -> Result<QueryStep<Input, LookupAreaCodesOperation>, ValidationError> {
    if config.connection.provider != r"showapi" {
        return Err(ValidationError::new(
            "ShowAPI connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn form_field(name: &str, value: &str) -> String {
    form_urlencoded::Serializer::new(String::new())
        .append_pair(name, value)
        .finish()
        .replace('*', "%2A")
        .replace("%7E", "~")
}
fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 512 && key.bytes().all(|byte| byte.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<AreaCodeMatches> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid ShowAPI response",
    )
}
fn read_matches(body: &[u8]) -> Option<QueryAttempt<AreaCodeMatches>> {
    let wire: WireFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = wire.optional::<i64>("showapi_res_code").ok()??;
    let data = wire
        .optional::<WireFields>("showapi_res_body")
        .ok()?
        .unwrap_or_default();
    let business = data.optional::<i64>("ret_code").ok()?;
    let rows = data.optional::<Vec<Option<WireFields>>>("list").ok()?;
    let mut matches = Vec::new();
    let has_list = rows.is_some();
    for row in rows.unwrap_or_default() {
        let row = row.unwrap_or_default();
        matches.push(AreaCodeMatch {
            province: row.optional::<String>("prov").ok()?.unwrap_or_default(),
            area: row.optional::<String>("area").ok()?.unwrap_or_default(),
            area_code: row.optional::<String>("areacode").ok()?.unwrap_or_default(),
        });
    }
    if code != 0 {
        let kind = if code == -1004 {
            FailureKind::Authentication
        } else {
            FailureKind::ProviderRejection
        };
        return Some(rejected(
            "providerRejected",
            kind,
            "ShowAPI rejected the lookup",
        ));
    }
    if business? != 0 {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "ShowAPI rejected the place name",
        ));
    }
    if !has_list
        || matches.len() > 100
        || matches
            .iter()
            .any(|row| row.area.is_empty() || row.area_code.is_empty())
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        AreaCodeMatches { matches },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<AreaCodeMatches> {
    QueryAttempt::branch(
        branch,
        AreaCodeMatches::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"showapi", "lookupAreaCodes", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<AreaCodeMatches> {
    QueryAttempt::retry(
        Failure::new(kind, r"showapi", "lookupAreaCodes", message),
        delay,
    )
}
