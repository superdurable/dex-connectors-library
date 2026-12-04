// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read current weather and five-day forecasts from OpenWeatherMap in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Per-request timeout and maximum body size used by the OpenWeatherMap queries.
pub struct Config {
    /// OpenWeatherMap API base URL for weather and forecast queries. Blank selects the public API.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.openweathermap.org".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated OpenWeatherMap API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("openweathermap", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("OpenWeatherMap connection is missing")?;
        if entry.provider != "openweathermap" {
            return Err("OpenWeatherMap project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid OpenWeatherMap base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid OpenWeatherMap timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid OpenWeatherMap response size setting")?
                }
                _ => return Err("unknown OpenWeatherMap setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("api_key")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing API key")?,
                ))
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let base = providerhttp::validate_base_url(if config.base_url.is_empty() {
            &defaults.base_url
        } else {
            &config.base_url
        })?;
        let policy = if base.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(&base, config.max_response_bytes, credentials, http)
    }
    /// Supply the transport used for OpenWeatherMap requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "OpenWeatherMap response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read current weather for the selected coordinates.
    pub fn get_current_weather(self: &Arc<Self>) -> GetCurrentWeatherOperation {
        GetCurrentWeatherOperation(self.clone())
    }
    /// Read the five-day forecast for the selected coordinates.
    pub fn get_forecast(self: &Arc<Self>) -> GetForecastOperation {
        GetForecastOperation(self.clone())
    }
    fn resolve_key(&self, call: &Call<'_>) -> Result<SecretString, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let value = account.reveal();
        if value.is_empty() || !value.bytes().all(|b| (33..=126).contains(&b)) {
            return Err(FailureKind::Authentication);
        }
        Ok(account)
    }
    fn send(
        &self,
        key: &SecretString,
        path: &str,
        coordinates: &str,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let key = form_urlencoded::Serializer::new(String::new())
            .append_pair("appid", key.reveal())
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}{path}?{key}{coordinates}", self.endpoint),
        )
        .header("Accept", "application/json");
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
