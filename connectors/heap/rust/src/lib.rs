// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Heap property updates and deduplicated event writes for Dex Flows.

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
use sdk::{FailureKind, ValidationError};
use std::{sync::Arc, time::Duration};

/// Heap environment, endpoint, timeout, and response limit.
pub struct Config {
    /// Non-secret numeric Heap environment ID, required for writes.
    pub app_id: String,
    /// Heap API root. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API request. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            app_id: String::new(),
            base_url: "https://heapanalytics.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated Heap API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    app_id: String,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its app ID and request limits.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("heap", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Heap connection is missing")?;
        if entry.provider != "heap" {
            return Err("Heap project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "appId" => config.app_id = value.as_str().ok_or("invalid Heap app ID")?.to_owned(),
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Heap API URL setting")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Heap timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Heap response size setting")?
                }
                _ => return Err("unknown Heap setting".into()),
            }
        }
        Ok(Self::new(config)?)
    }

    /// Construct the HTTP client after validating the Heap settings.
    pub fn new(mut config: Config) -> Result<Self, ValidationError> {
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
            config.app_id,
            http,
        )
    }
    /// Bind an injected transport to the app ID, base URL, and positive response limit in bytes.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        app_id: String,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if app_id.is_empty() || app_id.len() > 32 || !app_id.bytes().all(|b| b.is_ascii_digit()) {
            return Err(ValidationError::new(
                "Heap app ID must contain 1 to 32 decimal digits",
            ));
        }
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new("Heap response limit must be positive"));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            app_id,
            http,
        })
    }

    /// Bind the setUserProperties mutation to this Heap environment.
    pub fn set_user_properties(self: &Arc<Self>) -> SetUserPropertiesOperation {
        SetUserPropertiesOperation(self.clone())
    }
    /// Bind the setAccountProperties mutation to this Heap environment.
    pub fn set_account_properties(self: &Arc<Self>) -> SetAccountPropertiesOperation {
        SetAccountPropertiesOperation(self.clone())
    }
    /// Bind the trackEvent mutation to this Heap environment.
    pub fn track_event(self: &Arc<Self>) -> TrackEventOperation {
        TrackEventOperation(self.clone())
    }

    fn post(&self, path: &str, body: Vec<u8>) -> Result<ProviderHttpResponse, FailureKind> {
        let request = ProviderHttpRequest::new("POST", format!("{}{path}", self.endpoint))
            .header("Content-Type", "application/json")
            .header("Accept", "application/json")
            .body(body);
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}
