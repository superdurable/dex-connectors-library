// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! TDengine read-only metadata queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;
mod response;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Database credentials resolved for each HTTP request.
#[derive(Clone)]
pub struct Credentials {
    /// Instance-specific HTTPS origin.
    pub cloud_url: SecretString,
    /// Instance-specific REST token.
    pub cloud_token: SecretString,
}
/// Endpoint, per-request timeout and maximum body size used by the TDengine queries.
pub struct Config {
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(10),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated TDengine API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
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
        let key = sdk::projectconfig::ConnectionKey::new("taosdata", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("TDengine connection is missing")?;
        if entry.provider != "taosdata" {
            return Err("TDengine project connection provider differs".into());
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
                            .ok_or("invalid TDengine timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid TDengine response size setting")?
                }
                _ => return Err("unknown TDengine setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid credential fields".into());
                }
                let secret = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or("Missing credential")
                };
                Ok(Credentials {
                    cloud_url: secret("cloud_url")?,
                    cloud_token: secret("cloud_token")?,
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
        let http = ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?;
        Self::with_http_client(config.max_response_bytes, credentials, http)
    }
    /// Supply the transport used for TDengine requests.
    pub fn with_http_client(
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if !(1..=16 << 20).contains(&max_response_bytes) {
            return Err(ValidationError::new(
                "TDengine response limit must be positive",
            ));
        }
        Ok(Self {
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read the bounded databases catalog.
    pub fn list_databases(self: &Arc<Self>) -> ListDatabasesOperation {
        ListDatabasesOperation(self.clone())
    }
}
