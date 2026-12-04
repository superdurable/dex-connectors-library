// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Tuya device detail queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private application credentials resolved for each provider read.
#[derive(Clone)]
pub struct Credentials {
    /// Access ID of the linked cloud project.
    pub client_id: SecretString,
    /// Access secret used locally to sign requests.
    pub client_secret: SecretString,
}

/// Per-request timeout and maximum body size used by the Tuya queries.
pub struct Config {
    /// API base URL. An empty value selects the Tuya production endpoint.
    pub endpoint: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: "https://openapi.tuyacn.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Tuya API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    clock: fn() -> std::time::SystemTime,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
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
        let key = sdk::projectconfig::ConnectionKey::new("tuya", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Tuya connection is missing")?;
        if entry.provider != "tuya" {
            return Err("Tuya project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "endpoint" => config.endpoint = value.as_str().ok_or("invalid Tuya origin")?.into(),
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Tuya timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Tuya response size setting")?
                }
                _ => return Err("unknown Tuya setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Tuya credential fields".into());
                }
                Ok(Credentials {
                    client_id: SecretString::new(
                        fields
                            .get("client_id")
                            .and_then(|v| v.as_str())
                            .ok_or("Missing Tuya client ID")?,
                    ),
                    client_secret: SecretString::new(
                        fields
                            .get("client_secret")
                            .and_then(|v| v.as_str())
                            .ok_or("Missing Tuya client secret")?,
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
        if config.endpoint.is_empty() {
            config.endpoint = defaults.endpoint;
        }
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Self::with_http_client(
            config,
            credentials,
            http,
            std::time::SystemTime::now,
            Arc::new(|| {
                let mut nonce = [0u8; 16];
                getrandom::fill(&mut nonce).ok()?;
                Some(nonce)
            }),
        )
    }
    /// Bind a validated endpoint, response limit, transport and signing clock.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        clock: fn() -> std::time::SystemTime,
        nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        if !matches!(
            config.endpoint.as_str(),
            "https://openapi.tuyacn.com"
                | "https://openapi.tuyaus.com"
                | "https://openapi-ueaz.tuyaus.com"
                | "https://openapi.tuyaeu.com"
                | "https://openapi-weaz.tuyaeu.com"
                | "https://openapi.tuyain.com"
                | "https://openapi-sg.iotbing.com"
        ) {
            return Err(ValidationError::new("Unknown Tuya data center"));
        }
        if !(1..=16 << 20).contains(&config.max_response_bytes) || config.timeout.is_zero() {
            return Err(ValidationError::new(
                "Invalid Tuya response limit or timeout",
            ));
        }
        Ok(Self {
            credentials,
            http,
            clock,
            nonce,
            endpoint: config.endpoint,
            max_response_bytes: config.max_response_bytes,
        })
    }
    /// Read device metadata for a device linked to the project.
    pub fn get_device_details(self: &Arc<Self>) -> GetDeviceDetailsOperation {
        GetDeviceDetailsOperation(self.clone())
    }
}
