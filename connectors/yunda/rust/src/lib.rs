// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Yunda waybill balance queries for Dex Flows.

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
    /// Application key.
    pub app_key: SecretString,
    /// Application signing secret.
    pub app_secret: SecretString,
    /// Baima partner identifier.
    pub partner_id: SecretString,
    /// Baima account secret.
    pub baima_secret: SecretString,
}

/// Per-request timeout and maximum body size used by the Yunda queries.
pub struct Config {
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Yunda API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    timestamp_millis: fn() -> i64,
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
        let key = sdk::projectconfig::ConnectionKey::new("yunda", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Yunda connection is missing")?;
        if entry.provider != "yunda" {
            return Err("Yunda project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Yunda timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Yunda response size setting")?
                }
                _ => return Err("unknown Yunda setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 4 {
                    return Err("Invalid Yunda credential fields".into());
                }
                let secret = |field: &str| {
                    fields
                        .get(field)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or("Missing Yunda credential field")
                };
                Ok(Credentials {
                    app_key: secret("appKey")?,
                    app_secret: secret("appSecret")?,
                    partner_id: secret("partnerID")?,
                    baima_secret: secret("baimaSecret")?,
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
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Self::with_http_client(config.max_response_bytes, credentials, http, || {
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .map(|elapsed| elapsed.as_millis() as i64)
                .unwrap_or_else(|before| -(before.duration().as_millis() as i64))
        })
    }
    /// Bind the fixed Yunda endpoint to a transport, response limit in bytes and Unix millisecond clock.
    pub fn with_http_client(
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        timestamp_millis: fn() -> i64,
    ) -> Result<Self, ValidationError> {
        if !(1..=16 << 20).contains(&max_response_bytes) {
            return Err(ValidationError::new("Invalid Yunda response size limit"));
        }
        Ok(Self {
            timestamp_millis,
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read the authorized waybill balance with the selected application's credentials.
    pub fn get_waybill_balance(self: &Arc<Self>) -> GetWaybillBalanceOperation {
        GetWaybillBalanceOperation(self.clone())
    }
}
