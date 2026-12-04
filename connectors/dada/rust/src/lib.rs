// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Dada delivery order status for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Dada application key, signing secret, and merchant ID resolved for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Printable ASCII application key from the Dada console.
    pub app_key: String,
    /// Decimal merchant identifier issued by Dada.
    pub source_id: String,
    /// Application secret used locally to compute the v3 signature.
    pub app_secret: SecretString,
}

/// Per-request timeout and maximum body size used by the Dada queries.
pub struct Config {
    /// Dada API base URL, without a path.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 65536 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://newopen.imdada.cn".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}
/// A validated Dada API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("dada", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Dada connection is missing")?;
        if entry.provider != "dada" {
            return Err("Dada project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid Dada API base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Dada timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Dada response size setting")?
                }
                _ => return Err("unknown Dada setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid Dada credential fields".into());
                }
                let app_key = fields
                    .get("appKey")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Missing Dada app key")?
                    .to_owned();
                let app_secret = SecretString::new(
                    fields
                        .get("appSecret")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Dada application secret")?,
                );
                let source_id = fields
                    .get("sourceID")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Missing Dada source ID")?
                    .to_owned();
                Ok(Credentials {
                    source_id,
                    app_key,
                    app_secret,
                })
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
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Dada requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if endpoint
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new("Dada endpoint must be a host root"));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new("Dada response limit must be positive"));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read the current status of a Dada delivery order.
    pub fn query_order_status(self: &Arc<Self>) -> QueryOrderStatusOperation {
        QueryOrderStatusOperation::new(self.clone())
    }
}
