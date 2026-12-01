// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Hootsuite operations for Dex Flows.

mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod delete_message;
mod models;
mod queries;
mod schedule_post;

pub use credentials::{Credentials, project_credentials};
pub use delete_message::*;
pub use models::*;
pub use queries::*;
pub use schedule_post::*;

use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::projectconfig::ProjectConfigError;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
};
use sdk::{Call, CredentialProvider, ValidationError};
use std::sync::Arc;
use std::time::{Duration, SystemTime};

/// Endpoint, per-request timeout and maximum body size used by Hootsuite queries.
pub struct Config {
    /// Hootsuite API root. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://platform.hootsuite.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated Hootsuite API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and coordinated token renewal.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("hootsuite", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Hootsuite connection is missing")?;
        if entry.provider != "hootsuite" {
            return Err("Hootsuite project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Hootsuite API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = project_timeout(&value).ok_or("invalid Hootsuite timeout")?;
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Hootsuite response size setting")?
                }
                _ => return Err("unknown Hootsuite setting".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, connection_name)?),
        )?)
    }
    /// Construct a client with a redirect-safe transport and renewable credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let policy = if config
            .base_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(
            if config.timeout.is_zero() {
                defaults.timeout
            } else {
                config.timeout
            },
            policy,
        )?;
        Self::with_http_client(
            if config.base_url.is_empty() {
                &defaults.base_url
            } else {
                &config.base_url
            },
            if config.max_response_bytes == 0 {
                defaults.max_response_bytes
            } else {
                config.max_response_bytes
            },
            credentials,
            http,
        )
    }
    /// Supply the transport used for both token exchanges and bounded Hootsuite API reads.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Hootsuite response size limit must be positive",
            ));
        }
        let declaration =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Hootsuite authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Hootsuite",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
            refresh,
        })
    }
    /// Bind a query for profiles visible to the connected user.
    pub fn list_social_profiles(self: &Arc<Self>) -> ListSocialProfilesOperation {
        ListSocialProfilesOperation(self.clone())
    }

    /// Bind a lookup of one outbound message.
    pub fn get_message(self: &Arc<Self>) -> GetMessageOperation {
        GetMessageOperation(self.clone())
    }

    /// Bind a query for one page of scheduled messages.
    pub fn list_scheduled_posts(self: &Arc<Self>) -> ListScheduledPostsOperation {
        ListScheduledPostsOperation(self.clone())
    }

    /// Bind scheduling one outbound Hootsuite message.
    pub fn schedule_post(self: &Arc<Self>) -> SchedulePostOperation {
        SchedulePostOperation(self.clone())
    }

    /// Bind deleting an outbound Hootsuite message.
    pub fn delete_message(self: &Arc<Self>) -> DeleteMessageOperation {
        DeleteMessageOperation(self.clone())
    }

    fn resolve_credentials(&self, call: &Call<'_>) -> Result<Credentials, DispatchError> {
        let credentials = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
            .map_err(|error| {
                if sdk::is_reauthorization_required(&*error)
                    || error
                        .downcast_ref::<ProjectConfigError>()
                        .is_some_and(|error| {
                            matches!(
                                error,
                                ProjectConfigError::ObjectNotFound
                                    | ProjectConfigError::ConnectionNotSelected
                                    | ProjectConfigError::BrokerRejected(_)
                                    | ProjectConfigError::Invalid(_)
                            )
                        })
                {
                    DispatchError::Credential
                } else {
                    DispatchError::Request
                }
            })?;
        let token = credentials.access_token.reveal();
        if credentials.client_id.is_empty() || !providerhttp::is_header_safe_credential(token) {
            return Err(DispatchError::Credential);
        }
        Ok(credentials)
    }

    fn request(&self, method: &str, path: &str, credentials: &Credentials) -> ProviderHttpRequest {
        let token = credentials.access_token.reveal();
        ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {token}"))
            .header("User-Agent", "Dex Connector (https://superdurable.io)")
    }

    fn send(&self, call: &Call<'_>, method: &str, path: &str) -> Result<Exchange, DispatchError> {
        let credentials = self.resolve_credentials(call)?;
        let request = self.request(method, path, &credentials);
        let response = self
            .http
            .send_traced(&request)
            .map_err(|_| DispatchError::Request)?;
        let exchange = self.read_exchange(response, credentials);
        let token = exchange.credentials.access_token.reveal();
        if exchange.body.as_ref().is_ok_and(|body| {
            body.windows(token.len())
                .any(|part| part == token.as_bytes())
        }) {
            return Err(DispatchError::Credential);
        }
        Ok(exchange)
    }

    fn read_exchange(
        &self,
        mut response: providerhttp::ProviderHttpResponse,
        credentials: Credentials,
    ) -> Exchange {
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
        Exchange {
            status: response.status(),
            delay,
            body,
            credentials,
        }
    }
}

struct Exchange {
    status: u16,
    delay: f64,
    body: Result<Vec<u8>, ProviderHttpError>,
    credentials: Credentials,
}

enum DispatchError {
    Credential,
    Request,
}
fn project_timeout(value: &serde_json::Value) -> Option<Duration> {
    let nanoseconds = match value {
        serde_json::Value::String(text) => i64::try_from(parse_go_duration(text).ok()?).ok()?,
        _ => value.as_i64()?,
    };
    Some(Duration::from_nanos(u64::try_from(nanoseconds).ok()?))
}

fn parse_go_duration(value: &str) -> Result<i128, ValidationError> {
    let invalid = || ValidationError::new("Hootsuite timeout is invalid");
    if value.is_empty() || matches!(value, "0" | "+0" | "-0") {
        return Ok(0);
    }
    let (sign, mut rest) = match value.strip_prefix('-') {
        Some(rest) => (-1, rest),
        None => (1, value.strip_prefix('+').unwrap_or(value)),
    };
    if rest.is_empty() {
        return Err(invalid());
    }
    let mut total: i128 = 0;
    while !rest.is_empty() {
        let number_end = rest
            .find(|character: char| !(character.is_ascii_digit() || character == '.'))
            .ok_or_else(invalid)?;
        let number = &rest[..number_end];
        let (whole, fraction) = number.split_once('.').unwrap_or((number, ""));
        if (whole.is_empty() && fraction.is_empty()) || fraction.contains('.') {
            return Err(invalid());
        }
        rest = &rest[number_end..];
        let units: [(&str, i128); 8] = [
            ("ns", 1),
            ("us", 1_000),
            ("µs", 1_000),
            ("μs", 1_000),
            ("ms", 1_000_000),
            ("s", 1_000_000_000),
            ("m", 60_000_000_000),
            ("h", 3_600_000_000_000),
        ];
        let (unit_text, unit) = units
            .iter()
            .find(|(name, _)| rest.starts_with(name))
            .copied()
            .ok_or_else(invalid)?;
        rest = &rest[unit_text.len()..];
        let whole_value: i128 = if whole.is_empty() {
            0
        } else {
            whole.parse().map_err(|_| invalid())?
        };
        total = total
            .checked_add(whole_value.checked_mul(unit).ok_or_else(invalid)?)
            .ok_or_else(invalid)?;
        if !fraction.is_empty() {
            let digits = fraction.len().min(30);
            let fraction_value: i128 = fraction[..digits].parse().map_err(|_| invalid())?;
            let scale = 10_i128
                .checked_pow(u32::try_from(digits).map_err(|_| invalid())?)
                .ok_or_else(invalid)?;
            total += fraction_value.checked_mul(unit).ok_or_else(invalid)? / scale;
        }
        if total > i128::from(i64::MAX) + 1 {
            return Err(invalid());
        }
    }
    let maximum = if sign < 0 {
        i128::from(i64::MAX) + 1
    } else {
        i128::from(i64::MAX)
    };
    if total > maximum {
        return Err(invalid());
    }
    Ok(sign * total)
}
