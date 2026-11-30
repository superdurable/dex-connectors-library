// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Easemob user detail from a Dex Query Step.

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

/// Select a registered IM account by its lowercase user ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetUserDetailInput {
    /// Lowercase letters, digits, underscores, hyphens and periods are accepted within 64 bytes.
    pub user_id: String,
}
/// Nonsecret IM user information returned by Easemob.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UserDetail {
    /// Registered IM user ID.
    pub user_id: String,
    /// Easemob's internal user identifier.
    pub user_uuid: String,
    /// Account creation time in Unix milliseconds.
    pub created_at_milliseconds: i64,
    /// Last account modification in Unix milliseconds.
    pub modified_at_milliseconds: i64,
    /// Whether the account is active.
    pub activated: bool,
    /// Optional push notification nickname. Absent nicknames are empty.
    pub nickname: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Required host root for the application’s Easemob data center.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: String::new(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Application key in organization#application format.
    pub app_key: String,
    /// Client ID associated with the App Key.
    pub client_id: String,
    /// Private client secret sent only to the token endpoint.
    pub client_secret: SecretString,
}
struct CachedAppToken {
    token: String,
    fingerprint: [u8; 32],
    expires_at: Instant,
}
/// Bound user detail query. Construct once and share the HTTP client across calls.
pub struct GetUserDetailOperation {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
    token: Mutex<Option<CachedAppToken>>,
}

impl GetUserDetailOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("easemob", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Easemob connection is missing")?;
        if entry.provider != "easemob" {
            return Err("Easemob project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Easemob API root")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = if let Some(text) = value.as_str() {
                        parse_timeout(text).ok_or("invalid Easemob timeout")?
                    } else {
                        Duration::from_nanos(
                            value
                                .as_i64()
                                .and_then(|v| u64::try_from(v).ok())
                                .ok_or("invalid Easemob timeout")?,
                        )
                    };
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Easemob response size setting")?
                }
                _ => return Err("unknown Easemob setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid Easemob credential fields".into());
                }
                let field = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Easemob credential")
                };
                Ok(Credentials {
                    app_key: field("appKey")?.into(),
                    client_id: field("clientId")?.into(),
                    client_secret: SecretString::new(field("clientSecret")?),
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
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Easemob response size limit must be positive",
            ));
        }
        let base_url = sdk::providerhttp::validate_base_url(base_url)?;
        let parsed =
            url::Url::parse(&base_url).map_err(|_| ValidationError::new("Invalid Easemob host"))?;
        if parsed.path() != "/"
            || base_url
                .split_once("://")
                .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new("Easemob REST URL must be a host root"));
        }
        Ok(Self {
            base_url,
            credentials,
            http,
            max_response_bytes,
            token: Mutex::new(None),
        })
    }
}

impl Query for GetUserDetailOperation {
    type Input = GetUserDetailInput;
    type Output = UserDetail;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetUserDetail::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read_user(call, &input.user_id) {
            Ok(detail) => QueryAttempt::branch("found", detail, Receipt::default(), None),
            Err(attempt) => *attempt,
        }
    }
}
type ProviderResult<T> = Result<T, Box<QueryAttempt<UserDetail>>>;
impl GetUserDetailOperation {
    fn read_user(&self, call: &Call<'_>, id: &str) -> ProviderResult<UserDetail> {
        let invalid_credential = || {
            Box::new(rejected(
                "defect",
                FailureKind::Authentication,
                "Easemob credentials or user ID are invalid",
            ))
        };
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| invalid_credential())?;
        let (org, app) = keys
            .app_key
            .split_once('#')
            .ok_or_else(invalid_credential)?;
        if !valid_segment(org, 128, false)
            || !valid_segment(app, 128, false)
            || !valid_segment(id, 64, true)
            || keys.client_id.is_empty()
            || keys.client_id.len() > 256
            || keys.client_id.trim() != keys.client_id
            || keys.client_id.contains(['\r', '\n'])
            || keys.client_secret.reveal().is_empty()
        {
            return Err(invalid_credential());
        }
        let root = format!("{}/{org}/{app}", self.base_url);
        for force_refresh in [false, true] {
            let token = self.app_token(&keys, &root, force_refresh)?;
            let request = ProviderHttpRequest::new("GET", format!("{root}/users/{id}"))
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .header("Authorization", format!("Bearer {token}"));
            if let Some(body) = self.send(&request, !force_refresh)? {
                return decode_user(&body, id).ok_or_else(|| Box::new(invalid()));
            }
        }
        unreachable!("second user read always returns a decision")
    }
    fn app_token(
        &self,
        keys: &Credentials,
        root: &str,
        force_refresh: bool,
    ) -> ProviderResult<String> {
        let body=serde_json::to_vec(&serde_json::json!({"client_id":keys.client_id,"client_secret":keys.client_secret.reveal(),"grant_type":"client_credentials"})).expect("string token request");
        let fingerprint: [u8; 32] = Sha256::new()
            .chain_update(keys.app_key.as_bytes())
            .chain_update(&body)
            .finalize()
            .into();
        let mut cached = self.token.lock().expect("Easemob token cache");
        if !force_refresh
            && let Some(entry) = cached.as_ref()
            && entry.fingerprint == fingerprint
            && Instant::now() < entry.expires_at
        {
            return Ok(entry.token.clone());
        }
        let request = ProviderHttpRequest::new("POST", format!("{root}/token"))
            .header("Content-Type", "application/json")
            .header("Accept", "application/json")
            .body(body);
        let body = self
            .send(&request, false)?
            .expect("token exchange cannot request renewal");
        let response: provider_fields::TokenResponse =
            provider_fields::decode(&String::from_utf8_lossy(&body))
                .ok_or_else(|| Box::new(invalid()))?;
        if response.access_token.is_empty()
            || response.access_token.contains([' ', '\t', '\r', '\n'])
            || !(1..=365 * 24 * 3600).contains(&response.expires_in)
        {
            return Err(Box::new(invalid()));
        }
        let lifetime = Duration::from_secs(response.expires_in as u64);
        let expires_at = Instant::now() + lifetime - (lifetime / 10).min(Duration::from_secs(30));
        *cached = Some(CachedAppToken {
            token: response.access_token.clone(),
            fingerprint,
            expires_at,
        });
        Ok(response.access_token)
    }
    fn send(
        &self,
        request: &ProviderHttpRequest,
        renew_on_unauthorized: bool,
    ) -> ProviderResult<Option<Vec<u8>>> {
        let transport = || Box::new(retry(FailureKind::Transport, "Easemob request failed", 0.0));
        let mut response = self.http.send_traced(request).map_err(|_| transport())?;
        let status = response.status();
        if renew_on_unauthorized && status == 401 {
            return Ok(None);
        }
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match status {
            429 => {
                return Err(Box::new(retry(
                    FailureKind::RateLimit,
                    "Easemob rate limited the request",
                    delay,
                )));
            }
            408 | 500.. => {
                return Err(Box::new(retry(
                    FailureKind::Availability,
                    "Easemob is temporarily unavailable",
                    delay,
                )));
            }
            _ => {}
        }
        let body =
            read_bounded_body(&mut response, self.max_response_bytes).map_err(|e| match e {
                ProviderHttpError::BodyTooLarge(_) => Box::new(rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Easemob response exceeded the configured limit",
                )),
                _ => transport(),
            })?;
        if status != 200 {
            return Err(Box::new(rejected(
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("Easemob rejected HTTP {status}"),
            )));
        }
        Ok(Some(body))
    }
}
fn valid_segment(text: &str, maximum: usize, period: bool) -> bool {
    (1..=maximum).contains(&text.len())
        && text.bytes().all(|c| {
            c.is_ascii_lowercase()
                || c.is_ascii_digit()
                || c == b'_'
                || c == b'-'
                || period && c == b'.'
        })
}
fn decode_user(body: &[u8], id: &str) -> Option<UserDetail> {
    let mut response: provider_fields::UserResponse =
        provider_fields::decode(std::str::from_utf8(body).ok()?)?;
    if response.count != Some(1) || response.entities.len() != 1 {
        return None;
    }
    let user = response.entities.pop()?;
    if user.username != id || user.uuid.is_empty() || user.created <= 0 || user.modified <= 0 {
        return None;
    }
    Some(UserDetail {
        user_id: user.username,
        user_uuid: user.uuid,
        created_at_milliseconds: user.created,
        modified_at_milliseconds: user.modified,
        activated: user.activated?,
        nickname: user.nickname,
    })
}
/// Bind the user detail query to its branch targets and validate the Step configuration.
pub fn new_get_user_detail_step<Input>(
    config: QueryStepConfig<Input, GetUserDetailOperation>,
) -> Result<QueryStep<Input, GetUserDetailOperation>, ValidationError> {
    if config.connection.provider != r"easemob" {
        return Err(ValidationError::new(
            "Easemob connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn invalid() -> QueryAttempt<UserDetail> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Easemob response",
    )
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<UserDetail> {
    QueryAttempt::branch(
        branch,
        UserDetail::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"easemob", "getUserDetail", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<UserDetail> {
    QueryAttempt::retry(
        Failure::new(kind, r"easemob", "getUserDetail", message),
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
