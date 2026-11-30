// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Qiyuesuo contract queries for Dex Flows.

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
    /// Application token from the Qiyuesuo developer console.
    pub app_token: SecretString,
    /// Private application key.
    pub app_secret: SecretString,
}

/// Per-request timeout and maximum body size used by the Qiyuesuo queries.
pub struct Config {
    /// API base URL. An empty value selects the Qiyuesuo production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2097152 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://openapi.qiyuesuo.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}
/// A validated Qiyuesuo API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    signing_values: fn() -> Option<(u64, String)>,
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
        let key = sdk::projectconfig::ConnectionKey::new("qiyuesuo", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Qiyuesuo connection is missing")?;
        if entry.provider != "qiyuesuo" {
            return Err("Qiyuesuo project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Qiyuesuo origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Qiyuesuo timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Qiyuesuo response size setting")?
                }
                _ => return Err("unknown Qiyuesuo setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Qiyuesuo credential fields".into());
                }
                Ok(Credentials {
                    app_token: SecretString::new(
                        fields
                            .get("app_token")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing Qiyuesuo application token")?,
                    ),
                    app_secret: SecretString::new(
                        fields
                            .get("app_secret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Qiyuesuo signing key")?,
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
        let origin = if config.base_url.is_empty() {
            defaults.base_url
        } else {
            config.base_url
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Self::with_http_client(
            &origin,
            config.max_response_bytes,
            signing_values,
            credentials,
            http,
        )
    }
    /// Bind a transport, a validated API base URL, and a positive byte limit and a source of Unix milliseconds and UUID nonces.
    pub fn with_http_client(
        origin: &str,
        max_response_bytes: usize,
        signing_values: fn() -> Option<(u64, String)>,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(origin)?;
        if !matches!(
            origin.strip_suffix('/').unwrap_or(&origin),
            "https://openapi.qiyuesuo.com" | "https://openapi.qiyuesuo.cn"
        ) {
            return Err(ValidationError::new("Invalid Qiyuesuo origin"));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Qiyuesuo response limit must be positive",
            ));
        }
        Ok(Self {
            signing_values,
            base_url: origin.trim_end_matches('/').into(),
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read one contract page with the selected application's credentials.
    pub fn list_contracts(self: &Arc<Self>) -> ListContractsOperation {
        ListContractsOperation(self.clone())
    }
}

fn signing_values() -> Option<(u64, String)> {
    let millis = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .ok()?
        .as_millis()
        .try_into()
        .ok()?;
    let mut bytes = [0u8; 16];
    getrandom::fill(&mut bytes).ok()?;
    Some((
        millis,
        uuid::Builder::from_random_bytes(bytes)
            .into_uuid()
            .to_string(),
    ))
}
