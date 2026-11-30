// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! SfExpress standard route queries for Dex Flows.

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
    /// Partner ID of the authorized SF Express application.
    pub partner_id: String,
    /// Private checkword used to sign route queries.
    pub checkword: SecretString,
}

/// Per-request timeout and maximum body size used by the SfExpress queries.
pub struct Config {
    /// API base URL. An empty value selects the SfExpress production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://bspgw.sf-express.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated SfExpress API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("sfexpress", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("SfExpress connection is missing")?;
        if entry.provider != "sfexpress" {
            return Err("SfExpress project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid SfExpress origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid SfExpress timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid SfExpress response size setting")?
                }
                _ => return Err("unknown SfExpress setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid SfExpress credential fields".into());
                }
                Ok(Credentials {
                    partner_id: String::from(
                        fields
                            .get("partner_id")
                            .and_then(|v| v.as_str())
                            .ok_or("Missing SfExpress client ID")?,
                    ),
                    checkword: SecretString::new(
                        fields
                            .get("checkword")
                            .and_then(|v| v.as_str())
                            .ok_or("Missing SfExpress client secret")?,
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
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(
                config.timeout,
                if config.base_url.starts_with("http://") {
                    AddressPolicy::PrivateNetworkHttp
                } else {
                    AddressPolicy::PublicHttps
                },
            )?,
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
        let origin = dex_connectors_sdk::providerhttp::validate_base_url(&config.base_url)?;
        if config.max_response_bytes == 0 || config.timeout.is_zero() {
            return Err(ValidationError::new(
                "Invalid SfExpress response limit or timeout",
            ));
        }
        Ok(Self {
            credentials,
            http,
            clock,
            nonce,
            base_url: origin,
            max_response_bytes: config.max_response_bytes,
        })
    }
    /// Read standard routes for an application-owned waybill.
    pub fn query_routes(self: &Arc<Self>) -> QueryRoutesOperation {
        QueryRoutesOperation(self.clone())
    }
}
