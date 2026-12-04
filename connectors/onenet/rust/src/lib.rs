// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! OneNET device detail queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private application credentials resolved for each provider read.
#[derive(Clone)]
pub struct Credentials {
    /// Numeric OneNET user ID used in the authorization resource.
    pub user_id: String,
    /// Standard Base64-encoded signing key.
    pub access_key: SecretString,
    /// Product ID sent with the device name.
    pub product_id: String,
}

/// Per-request timeout and maximum body size used by the OneNet queries.
pub struct Config {
    /// API base URL. An empty value selects the OneNet production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 65536 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://iot-api.heclouds.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}
/// A validated OneNet API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    clock: fn() -> std::time::SystemTime,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, None)
    }
    /// Bind project settings and per-call credentials with an injected HTTP transport.
    pub fn from_project_with_transport(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Arc<dyn ProviderHttpTransport>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, Some(transport))
    }
    fn bind_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Option<Arc<dyn ProviderHttpTransport>>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("onenet", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("OneNet connection is missing")?;
        if entry.provider != "onenet" {
            return Err("OneNet project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid OneNet origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid OneNet timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid OneNet response size setting")?
                }
                _ => return Err("unknown OneNet setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid OneNET credential fields".into());
                }
                Ok(Credentials {
                    user_id: fields
                        .get("userId")
                        .and_then(|v| v.as_str())
                        .ok_or("Missing OneNET user ID")?
                        .to_owned(),
                    product_id: fields
                        .get("productId")
                        .and_then(|v| v.as_str())
                        .ok_or("Missing OneNET product ID")?
                        .to_owned(),
                    access_key: SecretString::new(
                        fields
                            .get("accessKey")
                            .and_then(|v| v.as_str())
                            .ok_or("Missing OneNET access key")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::bind(config, Arc::new(provider), transport)?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::bind(config, credentials, None)
    }
    fn bind(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        transport: Option<Arc<dyn ProviderHttpTransport>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, policy)?,
        };
        Self::with_http_client(config, credentials, http, std::time::SystemTime::now)
    }
    /// Bind a validated endpoint, response limit, transport and signing clock.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        clock: fn() -> std::time::SystemTime,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(&config.base_url)?;
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new("OneNET API URL must be a host root"));
        }
        if config.max_response_bytes == 0 {
            return Err(ValidationError::new("Invalid OneNet response limit"));
        }
        Ok(Self {
            credentials,
            http,
            clock,
            base_url: origin.trim_end_matches('/').into(),
            max_response_bytes: config.max_response_bytes,
        })
    }
    /// Read device metadata for the configured product.
    pub fn query_device_detail(self: &Arc<Self>) -> QueryDeviceDetailOperation {
        QueryDeviceDetailOperation(self.clone())
    }
}
