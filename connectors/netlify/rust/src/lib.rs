// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Netlify site and deploy operations for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpRequest, ProviderHttpResponse,
};
use sdk::{Call, CredentialProvider, Failure, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// The personal access token resolved for each attempt of the named connection.
pub type Credentials = SecretString;

/// Endpoint, per-request timeout and maximum body size used by Netlify requests.
pub struct Config {
    /// Netlify API root for the workspace. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API request. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.netlify.com/api/v1".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2 << 20,
        }
    }
}
/// A validated Netlify API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call access token.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("netlify", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Netlify connection is missing")?;
        if entry.provider != "netlify" {
            return Err("Netlify project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Netlify API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout =
                        project_timeout(&value).ok_or("invalid Netlify timeout setting")?;
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Netlify response size setting")?
                }
                _ => return Err("unknown Netlify setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Netlify credential fields".into());
                }
                fields
                    .get("access_token")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Netlify personal access token".into())
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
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
        Self::with_http_client(
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Netlify requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?
            .trim_end_matches('/')
            .to_owned();
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Netlify response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// List the first page of accessible sites.
    pub fn list_sites(self: &Arc<Self>) -> ListSitesOperation {
        ListSitesOperation(self.clone())
    }
    /// List deploys belonging to a site.
    pub fn list_deploys(self: &Arc<Self>) -> ListDeploysOperation {
        ListDeploysOperation(self.clone())
    }
    /// Read the selected Netlify site.
    pub fn get_site(self: &Arc<Self>) -> GetSiteOperation {
        GetSiteOperation(self.clone())
    }
    /// Read one deploy belonging to a site.
    pub fn get_deploy(self: &Arc<Self>) -> GetDeployOperation {
        GetDeployOperation(self.clone())
    }
    /// Delete the selected Netlify site.
    pub fn delete_site(self: &Arc<Self>) -> DeleteSiteOperation {
        DeleteSiteOperation(self.clone())
    }
    /// Cancel the selected Netlify deploy.
    pub fn cancel_deploy(self: &Arc<Self>) -> CancelDeployOperation {
        CancelDeployOperation(self.clone())
    }

    fn send(
        &self,
        call: &Call<'_>,
        operation: &str,
        method: &str,
        path: &str,
    ) -> Result<(ProviderHttpResponse, SecretString), Failure> {
        let token = self.credentials.resolve(call).map_err(|_| {
            Failure::new(
                FailureKind::Authentication,
                "netlify",
                operation,
                "connection credentials are unavailable",
            )
        })?;
        if token.reveal().is_empty() || !providerhttp::is_header_safe_credential(token.reveal()) {
            return Err(Failure::new(
                FailureKind::Authentication,
                "netlify",
                operation,
                "connection credentials are invalid",
            ));
        }
        let request = ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {}", token.reveal()));
        self.http
            .send_traced(&request)
            .map(|response| (response, token))
            .map_err(|_| {
                Failure::new(
                    FailureKind::Availability,
                    "netlify",
                    operation,
                    "Netlify request failed",
                )
            })
    }
}

fn project_timeout(value: &serde_json::Value) -> Option<Duration> {
    let nanoseconds = match value {
        serde_json::Value::String(text) => i64::try_from(parse_go_duration(text).ok()?).ok()?,
        _ => value.as_i64()?,
    };
    Some(Duration::from_nanos(u64::try_from(nanoseconds).ok()?))
}

fn parse_go_duration(value: &str) -> Result<i128, ValidationError> {
    let invalid = || ValidationError::new("Netlify timeout is invalid");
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

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn project_timeout_accepts_go_units_and_stored_nanoseconds() {
        assert_eq!(
            project_timeout(&json!("1m0.25s")),
            Some(Duration::from_millis(60_250))
        );
        assert_eq!(
            project_timeout(&json!(1_500)),
            Some(Duration::from_nanos(1_500))
        );
        for invalid in [json!("7"), json!("1day"), json!(-20), json!(true)] {
            assert_eq!(project_timeout(&invalid), None);
        }
    }
}
