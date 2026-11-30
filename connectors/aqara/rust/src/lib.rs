// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Aqara device list from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;

use md5::{Digest, Md5};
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

/// ListDevicesInput selects one bounded page from the authorized account's devices.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDevicesInput {
    /// PageNum is a one-based page number; zero selects page one.
    pub page_num: i64,
    /// PageSize is a count from 1 to 100; zero selects Aqara's documented default of 50.
    pub page_size: i64,
}
/// Device contains non-secret device identity and online state.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Device {
    /// DeviceID is Aqara's stable device ID.
    pub device_id: String,
    /// DeviceName is the user-assigned display name.
    pub device_name: String,
    /// Model is Aqara's device model identifier.
    pub model: String,
    /// ModelType is 1 or 2 for a gateway and 3 for a child device.
    pub model_type: i64,
    /// Online reports the documented state value 1.
    pub online: bool,
    /// FirmwareVersion is the installed firmware version if reported.
    pub firmware_version: String,
    /// PositionID is the provider location ID if reported.
    pub position_id: String,
    /// ParentDeviceID is the gateway device ID for a child device.
    pub parent_device_id: String,
    /// TimeZone is the device's reported timezone if available.
    pub time_zone: String,
}
/// DevicePage contains one page and the provider's total matching count.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DevicePage {
    /// TotalCount is the provider's total device count.
    pub total_count: i64,
    /// PageNum is the one-based page number requested.
    pub page_num: i64,
    /// PageSize is the page size requested.
    pub page_size: i64,
    /// Devices contains no more than PageSize entries.
    pub devices: Vec<Device>,
}
/// Settings for a single provider request.
pub struct Config {
    /// API base URL. Defaults to the public Aqara endpoint.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://open-cn.aqara.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Application identifier paired with the signing key.
    pub app_id: String,
    /// Key identifier sent with each query.
    pub key_id: String,
    /// Application key used only to generate request signatures.
    pub app_key: SecretString,
    /// Account or project access token sent to Aqara.
    pub access_token: SecretString,
}
/// Bound device list query. Construct once and share the HTTP client across calls.
pub struct ListDevicesOperation {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl ListDevicesOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("aqara", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Aqara connection is missing")?;
        if entry.provider != "aqara" {
            return Err("Aqara project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Aqara API root")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = if let Some(text) = value.as_str() {
                        parse_timeout(text).ok_or("invalid Aqara timeout")?
                    } else {
                        Duration::from_nanos(
                            value
                                .as_i64()
                                .and_then(|v| u64::try_from(v).ok())
                                .ok_or("invalid Aqara timeout")?,
                        )
                    };
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Aqara response size setting")?
                }
                _ => return Err("unknown Aqara setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 4 {
                    return Err("Invalid Aqara credential fields".into());
                }
                let field = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Aqara credential")
                };
                Ok(Credentials {
                    app_key: SecretString::new(field("app_key")?),
                    access_token: SecretString::new(field("access_token")?),
                    app_id: field("app_id")?.into(),
                    key_id: field("key_id")?.into(),
                })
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
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            credentials,
            http,
            config.max_response_bytes,
        )
    }

    /// Bind a caller-supplied transport and a base URL and a positive byte limit.
    pub fn with_http_client(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        Self::with_signing_sources(
            base_url,
            credentials,
            http,
            max_response_bytes,
            Arc::new(|| {
                let mut nonce = [0u8; 16];
                getrandom::fill(&mut nonce).ok()?;
                Some(nonce)
            }),
            Arc::new(SystemTime::now),
        )
    }

    /// Bind signing sources along with the HTTP transport. A missing nonce retries before dispatch.
    pub fn with_signing_sources(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Aqara response size limit must be positive",
            ));
        }
        let base_url = sdk::providerhttp::validate_base_url(base_url)?;
        Ok(Self {
            base_url,
            nonce,
            clock,
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListDevicesOperation {
    type Input = ListDevicesInput;
    type Output = DevicePage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDevices::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let page_num = if input.page_num == 0 {
            1
        } else {
            input.page_num
        };
        let page_size = if input.page_size == 0 {
            50
        } else {
            input.page_size
        };
        if !(1..=1_000_000).contains(&page_num) || !(1..=100).contains(&page_size) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid Aqara device pagination",
            );
        }
        let account = match self.credentials.resolve(call) {
            Ok(account) if valid_credentials(&account) => account,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Aqara credentials are unavailable or invalid",
                );
            }
        };
        let Some(nonce) = (self.nonce)() else {
            return retry(
                FailureKind::Availability,
                "Aqara signing nonce is unavailable",
                0.0,
            );
        };
        let timestamp = match (self.clock)().duration_since(SystemTime::UNIX_EPOCH) {
            Ok(elapsed) => elapsed.as_millis() as i128,
            Err(before) => -(before.duration().as_nanos().div_ceil(1_000_000) as i128),
        };
        let request = signed_request(
            &self.base_url,
            page_num,
            page_size,
            &account,
            &nonce,
            timestamp,
        );
        self.read_response(&request, page_num, page_size)
    }
}
impl ListDevicesOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        page_num: i64,
        page_size: i64,
    ) -> QueryAttempt<DevicePage> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Aqara request failed", 0.0),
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
                "Aqara temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Aqara response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Availability, "Aqara response interrupted", 0.0);
            }
        };
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                400 | 404 => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            };
            return rejected(
                "providerRejected",
                kind,
                &format!("Aqara rejected HTTP {status}"),
            );
        }
        decode_page(&body, page_num, page_size, delay).unwrap_or_else(invalid)
    }
}
/// Bind the device list query to its branch targets and validate the Step configuration.
pub fn new_list_devices_step<Input>(
    config: QueryStepConfig<Input, ListDevicesOperation>,
) -> Result<QueryStep<Input, ListDevicesOperation>, ValidationError> {
    if config.connection.provider != r"aqara" {
        return Err(ValidationError::new("Aqara connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn signed_request(
    base_url: &str,
    page_num: i64,
    page_size: i64,
    account: &Credentials,
    nonce: &[u8; 16],
    time: i128,
) -> ProviderHttpRequest {
    let nonce = hex::encode(nonce);
    let canonical = format!(
        "Accesstoken={}&Appid={}&Keyid={}&Nonce={nonce}&Time={time}{}",
        account.access_token.reveal(),
        account.app_id,
        account.key_id,
        account.app_key.reveal()
    )
    .to_ascii_lowercase();
    let signature = hex::encode(Md5::digest(canonical.as_bytes()));
    let body = format!(
        r#"{{"intent":"query.device.info","data":{{"pageNum":{page_num},"pageSize":{page_size}}}}}"#
    );
    ProviderHttpRequest::new("POST", format!("{base_url}/v3.0/open/api"))
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .header("Accesstoken", account.access_token.reveal())
        .header("Appid", &account.app_id)
        .header("Keyid", &account.key_id)
        .header("Nonce", nonce)
        .header("Time", time.to_string())
        .header("Sign", signature)
        .body(body.into_bytes())
}
fn valid_credentials(account: &Credentials) -> bool {
    [
        &account.app_id,
        &account.key_id,
        account.app_key.reveal(),
        account.access_token.reveal(),
    ]
    .into_iter()
    .all(|v| (1..=512).contains(&v.len()) && v.bytes().all(|b| (33..=126).contains(&b)))
}
fn invalid() -> QueryAttempt<DevicePage> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Aqara response",
    )
}
fn decode_page(
    body: &[u8],
    page_num: i64,
    page_size: i64,
    delay: f64,
) -> Option<QueryAttempt<DevicePage>> {
    let envelope = provider_fields::decode(body)?;
    let code = envelope.code?;
    if code != 0 {
        return Some(match code {
            429 => retry(
                FailureKind::RateLimit,
                "Aqara rate limited the request",
                delay,
            ),
            100 | 104 | 500 | 501 => retry(
                FailureKind::Availability,
                "Aqara is temporarily unavailable",
                delay,
            ),
            _ => rejected(
                "providerRejected",
                match code {
                    106 | 107 | 108 | 109 | 804 | 2002 | 2004 | 2005 => FailureKind::Authentication,
                    403 | 603 | 706 | 717 | 755 | 756 | 803 | 2008 | 2010 | 2013 | 2014 => {
                        FailureKind::Authorization
                    }
                    101 | 102 | 103 | 105 | 302 | 303 | 304 | 305 | 306 | 604 => {
                        FailureKind::Validation
                    }
                    _ => FailureKind::ProviderRejection,
                },
                &format!("Aqara rejected the query with code {code}"),
            ),
        });
    }
    let data = envelope.result.data?;
    if envelope.result.totalcount < 0 || data.len() as i64 > page_size {
        return None;
    }
    let mut devices = Vec::with_capacity(data.len());
    for row in data {
        if row.did.is_empty() || row.model.is_empty() {
            return None;
        }
        let online = match row.state? {
            0 => false,
            1 => true,
            _ => return None,
        };
        devices.push(Device {
            device_id: row.did,
            device_name: row.devicename,
            model: row.model,
            model_type: row.modeltype,
            online,
            firmware_version: row.firmwareversion,
            position_id: row.positionid,
            parent_device_id: row.parentdid,
            time_zone: row.timezone,
        });
    }
    Some(QueryAttempt::branch(
        "listed",
        DevicePage {
            total_count: envelope.result.totalcount,
            page_num,
            page_size,
            devices,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<DevicePage> {
    QueryAttempt::branch(
        branch,
        DevicePage::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"aqara", "listDevices", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<DevicePage> {
    QueryAttempt::retry(Failure::new(kind, r"aqara", "listDevices", message), delay)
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
