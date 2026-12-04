// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! List FXiaoke CRM object metadata with a credential-bound Dex Query.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;

use sha2::{Digest, Sha256};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant, SystemTime};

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

/// Select all object definitions visible to the configured employee.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
pub struct ListObjectMetadataInput {}
/// Names and availability of one CRM object.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ObjectMetadata {
    /// Stable API name of the object.
    pub api_name: String,
    /// Localized display name.
    pub display_name: String,
    /// Whether the object is available.
    pub active: bool,
}
/// Object definitions in provider display order.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
pub struct ListObjectMetadataOutput {
    /// Objects visible to the selected employee; an empty list is a successful result.
    pub objects: Vec<ObjectMetadata>,
}
/// Settings for a single provider request.
pub struct Config {
    /// Official OpenAPI host name. Defaults to open.fxiaoke.com.
    pub cloud_host: String,
    /// Required nonsecret CRM employee identifier for the access context.
    pub employee_id: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            cloud_host: "open.fxiaoke.com".into(),
            employee_id: String::new(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Assigned enterprise application ID.
    pub app_id: String,
    /// Private enterprise application secret.
    pub app_secret: SecretString,
    /// Permanent authorization code for the enterprise.
    pub permanent_code: SecretString,
}
#[derive(Clone)]
struct CachedToken {
    token: String,
    enterprise_account: String,
    fingerprint: [u8; 32],
    expires_at: Instant,
}
/// Bound object metadata query. Construct once and share the HTTP client across calls.
pub struct ListObjectMetadataOperation {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
    employee_id: String,
    trace_id: Arc<dyn Fn() -> uuid::Uuid + Send + Sync>,
    token: Mutex<Option<CachedToken>>,
}

impl ListObjectMetadataOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::from_project_with_transport(project, connection_name, None)
    }
    /// Load the named project connection with an optional caller-owned transport for a trusted proxy or test provider.
    pub fn from_project_with_transport(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Option<Arc<dyn sdk::providerhttp::ProviderHttpTransport>>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("fxiaoke", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("FXiaoke connection is missing")?;
        if entry.provider != "fxiaoke" {
            return Err("FXiaoke project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "cloudHost" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "cloudHost" => {
                    config.cloud_host = value.as_str().ok_or("invalid FXiaoke cloud host")?.into()
                }
                "employeeId" => {
                    config.employee_id = value.as_str().ok_or("invalid FXiaoke employee ID")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = if let Some(text) = value.as_str() {
                        parse_timeout(text).ok_or("invalid FXiaoke timeout")?
                    } else {
                        Duration::from_nanos(
                            value
                                .as_i64()
                                .and_then(|v| u64::try_from(v).ok())
                                .ok_or("invalid FXiaoke timeout")?,
                        )
                    };
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid FXiaoke response size setting")?
                }
                _ => return Err("unknown FXiaoke setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid FXiaoke credential fields".into());
                }
                let field = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing FXiaoke credential")
                };
                Ok(Credentials {
                    app_id: field("app_id")?.into(),
                    app_secret: SecretString::new(field("app_secret")?),
                    permanent_code: SecretString::new(field("permanent_code")?),
                })
            }),
            None,
        )?;
        if config.timeout.is_zero() {
            config.timeout = Config::default().timeout;
        }
        let http = match transport {
            Some(transport) => ProviderHttpClient::with_transport(transport, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Ok(Self::with_http_client(
            config,
            Arc::new(provider),
            http,
            Arc::new(uuid::Uuid::new_v4),
        )?)
    }
    /// Construct a bounded HTTPS client using the configured cloud and employee context.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let timeout = if config.timeout.is_zero() {
            Config::default().timeout
        } else {
            config.timeout
        };
        let http = ProviderHttpClient::new(timeout, AddressPolicy::PublicHttps)?;
        Self::with_http_client(config, credentials, http, Arc::new(uuid::Uuid::new_v4))
    }
    /// Bind a caller-owned HTTP client and a fresh request UUID source. Every request uses the configured official host.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        trace_id: Arc<dyn Fn() -> uuid::Uuid + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let host = if config.cloud_host.is_empty() {
            defaults.cloud_host
        } else {
            config.cloud_host
        };
        let limit = if config.max_response_bytes == 0 {
            defaults.max_response_bytes
        } else {
            config.max_response_bytes
        };
        if !valid_cloud_host(&host) || !identifier(&config.employee_id) || limit > 16 << 20 {
            return Err(ValidationError::new(
                "Invalid FXiaoke cloud host, employee ID or response limit",
            ));
        }
        Ok(Self {
            base_url: format!("https://{host}"),
            employee_id: config.employee_id,
            credentials,
            http,
            trace_id,
            max_response_bytes: limit,
            token: Mutex::new(None),
        })
    }
}

impl Query for ListObjectMetadataOperation {
    type Input = ListObjectMetadataInput;
    type Output = ListObjectMetadataOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListObjectMetadata::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.list_objects(call) {
            Ok(output) => QueryAttempt::branch("listed", output, Receipt::default(), None),
            Err(attempt) => *attempt,
        }
    }
}
type ProviderResult<T> = Result<T, Box<QueryAttempt<ListObjectMetadataOutput>>>;
impl ListObjectMetadataOperation {
    fn list_objects(&self, call: &Call<'_>) -> ProviderResult<ListObjectMetadataOutput> {
        let invalid_credentials = || {
            Box::new(rejected(
                "defect",
                FailureKind::Authentication,
                "Invalid FXiaoke credentials",
            ))
        };
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| invalid_credentials())?;
        if !identifier(&keys.app_id)
            || !secret(keys.app_secret.reveal())
            || !secret(keys.permanent_code.reveal())
        {
            return Err(invalid_credentials());
        }
        let token = self.access_token(&keys)?;
        let request = self
            .post("/cgi/crm/v2/object/list", b"{}".to_vec())
            .header("Authorization", format!("Bearer {}", token.token))
            .header("X-Fs-Ea", token.enterprise_account)
            .header("X-Fs-Userid", &self.employee_id);
        let response: provider_fields::CatalogResponse = self.read(&request)?;
        match response.errorcode.unwrap_or(0) {
            0 => {}
            20016 => {
                *self.token.lock().expect("token cache lock") = None;
                return Err(Box::new(retry(
                    FailureKind::Authentication,
                    "FXiaoke access token expired",
                    0.0,
                )));
            }
            code => return Err(code_decision(code, false)),
        }
        let objects = response
            .data
            .and_then(|data| data.objects)
            .ok_or_else(|| Box::new(invalid()))?;
        let mut output = Vec::with_capacity(objects.len());
        for object in objects {
            if object.describeapiname.is_empty() || object.describedisplayname.is_empty() {
                return Err(Box::new(invalid()));
            }
            output.push(ObjectMetadata {
                api_name: object.describeapiname,
                display_name: object.describedisplayname,
                active: object.isactive.ok_or_else(|| Box::new(invalid()))?,
            });
        }
        Ok(ListObjectMetadataOutput { objects: output })
    }
    fn access_token(&self, keys: &Credentials) -> ProviderResult<CachedToken> {
        let mut cache = self.token.lock().expect("token cache lock");
        let payload=serde_json::json!({"appId":keys.app_id,"appSecret":keys.app_secret.reveal(),"permanentCode":keys.permanent_code.reveal(),"grantType":"app_secret"}).to_string().into_bytes();
        let fingerprint: [u8; 32] = Sha256::digest(&payload).into();
        if let Some(token) = cache.as_ref()
            && token.fingerprint == fingerprint
            && Instant::now() < token.expires_at
        {
            return Ok(token.clone());
        }
        let response: provider_fields::TokenResponse =
            self.read(&self.post("/oauth2.0/token", payload))?;
        let code = response.errorcode.ok_or_else(|| Box::new(invalid()))?;
        if code != 0 {
            return Err(code_decision(code, true));
        }
        if !secret(&response.accesstoken)
            || !identifier(&response.ea)
            || !(1..=7200).contains(&response.expiresin)
        {
            return Err(Box::new(invalid()));
        }
        let token = CachedToken {
            token: response.accesstoken,
            enterprise_account: response.ea,
            fingerprint,
            expires_at: Instant::now()
                + Duration::from_secs((response.expiresin - 60).clamp(1, 6000) as u64),
        };
        *cache = Some(token.clone());
        Ok(token)
    }
    fn post(&self, path: &str, body: Vec<u8>) -> ProviderHttpRequest {
        ProviderHttpRequest::new(
            "POST",
            format!("{}{path}?thirdTraceId={}", self.base_url, (self.trace_id)()),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body(body)
    }
    fn read<T: provider_fields::ProviderField>(
        &self,
        request: &ProviderHttpRequest,
    ) -> ProviderResult<T> {
        let unavailable = || {
            Box::new(retry(
                FailureKind::Availability,
                "FXiaoke request failed",
                0.0,
            ))
        };
        let mut response = self.http.send_traced(request).map_err(|_| unavailable())?;
        let status = response.status();
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return Err(Box::new(retry(
                FailureKind::RateLimit,
                "FXiaoke rate limited the request",
                delay,
            )));
        }
        let body =
            read_bounded_body(&mut response, self.max_response_bytes).map_err(|err| match err {
                ProviderHttpError::BodyTooLarge(_) => Box::new(rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "FXiaoke response exceeded the configured limit",
                )),
                _ => unavailable(),
            })?;
        if status == 408 || status >= 500 {
            return Err(Box::new(retry(
                FailureKind::Availability,
                "FXiaoke is temporarily unavailable",
                delay,
            )));
        }
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(rejected(
                "providerRejected",
                kind,
                &format!("FXiaoke rejected HTTP {status}"),
            )));
        }
        provider_fields::decode(&String::from_utf8_lossy(&body)).ok_or_else(|| Box::new(invalid()))
    }
}
fn identifier(value: &str) -> bool {
    (1..=128).contains(&value.len())
        && value
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, b'-' | b'_'))
}
fn secret(value: &str) -> bool {
    (1..=1024).contains(&value.len()) && value.bytes().all(|c| (0x21..=0x7e).contains(&c))
}
fn valid_cloud_host(host: &str) -> bool {
    host == "open.fxiaoke.com"
        || (host.starts_with("open-")
            && host.len() <= 128
            && (host.ends_with(".fxiaoke.com") || host.ends_with(".sharecrm.com"))
            && !["..", "-.", ".-"].iter().any(|s| host.contains(s))
            && host
                .bytes()
                .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || matches!(c, b'-' | b'.')))
}
fn code_decision(code: i64, authenticating: bool) -> Box<QueryAttempt<ListObjectMetadataOutput>> {
    if matches!(code, -1 | -2 | 14001 | 30004 | 50009) {
        Box::new(retry(
            FailureKind::Availability,
            "FXiaoke is temporarily unavailable",
            0.0,
        ))
    } else {
        Box::new(rejected(
            "providerRejected",
            if authenticating {
                FailureKind::Authentication
            } else {
                FailureKind::ProviderRejection
            },
            &format!("FXiaoke rejected the request with code {code}"),
        ))
    }
}
/// Bind the object metadata query to its branch targets and validate the Step configuration.
pub fn new_list_object_metadata_step<Input>(
    config: QueryStepConfig<Input, ListObjectMetadataOperation>,
) -> Result<QueryStep<Input, ListObjectMetadataOperation>, ValidationError> {
    if config.connection.provider != r"fxiaoke" {
        return Err(ValidationError::new(
            "FXiaoke connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn invalid() -> QueryAttempt<ListObjectMetadataOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid FXiaoke response",
    )
}
fn rejected(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<ListObjectMetadataOutput> {
    QueryAttempt::branch(
        branch,
        ListObjectMetadataOutput::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"fxiaoke",
            "listObjectMetadata",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListObjectMetadataOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"fxiaoke", "listObjectMetadata", message),
        delay,
    )
}
fn parse_timeout(text: &str) -> Option<Duration> {
    let mut parts = text.strip_prefix('+').unwrap_or(text);
    if parts == "0" {
        return Some(Duration::ZERO);
    }
    if parts.is_empty() {
        return None;
    }
    let mut nanos = 0u64;
    while !parts.is_empty() {
        let length = parts
            .bytes()
            .take_while(|b| b.is_ascii_digit() || *b == b'.')
            .count();
        let (digits, tail) = parts.split_at(length);
        let (whole, fraction) = digits.split_once('.').unwrap_or((digits, ""));
        if (whole.is_empty() && fraction.is_empty())
            || !fraction.bytes().all(|b| b.is_ascii_digit())
        {
            return None;
        }
        let (unit, scale) = [
            ("ns", 1u64),
            ("us", 1_000),
            ("µs", 1_000),
            ("μs", 1_000),
            ("ms", 1_000_000),
            ("s", 1_000_000_000),
            ("m", 60_000_000_000),
            ("h", 3_600_000_000_000),
        ]
        .into_iter()
        .find(|(unit, _)| tail.starts_with(unit))?;
        let integer = if whole.is_empty() {
            0
        } else {
            whole.parse::<u64>().ok()?
        };
        let remainder = fraction
            .bytes()
            .rev()
            .fold(0, |n, b| (u64::from(b - b'0') * scale + n) / 10);
        nanos = nanos
            .checked_add(integer.checked_mul(scale)?)?
            .checked_add(remainder)?;
        parts = &tail[unit.len()..];
    }
    (nanos <= i64::MAX as u64).then_some(Duration::from_nanos(nanos))
}
