// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Weimob store queries for Dex Flows.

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
    /// Application ID from the Weimob developer console.
    pub client_id: String,
    /// Private application key.
    pub client_secret: SecretString,
    /// Optional decimal identifier for a specific authorized store.
    pub shop_id: String,
}

/// Per-request timeout and maximum body size used by the Weimob queries.
pub struct Config {
    /// API base URL. An empty value selects the Weimob production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 65536 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://dopen.weimob.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 65536,
        }
    }
}
/// A validated Weimob API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    token: std::sync::Mutex<Option<operations::StoreToken>>,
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
        let key = sdk::projectconfig::ConnectionKey::new("weimob", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Weimob connection is missing")?;
        if entry.provider != "weimob" {
            return Err("Weimob project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Weimob origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Weimob timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Weimob response size setting")?
                }
                _ => return Err("unknown Weimob setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields
                    .keys()
                    .any(|k| !matches!(k.as_str(), "clientID" | "clientSecret" | "shopID"))
                {
                    return Err("Unknown Weimob credential field".into());
                }
                Ok(Credentials {
                    client_id: fields
                        .get("clientID")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Weimob client ID")?
                        .into(),
                    client_secret: SecretString::new(
                        fields
                            .get("clientSecret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Weimob client secret")?,
                    ),
                    shop_id: match fields.get("shopID") {
                        Some(value) => value.as_str().ok_or("Invalid Weimob shop ID")?,
                        None => "",
                    }
                    .into(),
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
        let origin = if config.base_url.is_empty() {
            defaults.base_url
        } else {
            config.base_url
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(
                config.timeout,
                if origin.starts_with("http://") {
                    AddressPolicy::PrivateNetworkHttp
                } else {
                    AddressPolicy::PublicHttps
                },
            )?,
        };
        Self::with_http_client(&origin, config.max_response_bytes, credentials, http)
    }
    /// Bind a transport, a validated API base URL, and a positive store response size limit in bytes.
    pub fn with_http_client(
        origin: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(origin)?;
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new("Invalid Weimob origin"));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Weimob response limit must be positive",
            ));
        }
        Ok(Self {
            token: std::sync::Mutex::new(None),
            base_url: origin.trim_end_matches('/').into(),
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read the authorized store profile with the selected application's credentials.
    pub fn get_store_basic(self: &Arc<Self>) -> GetStoreBasicOperation {
        GetStoreBasicOperation(self.clone())
    }
}
