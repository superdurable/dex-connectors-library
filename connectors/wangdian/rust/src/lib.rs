// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Wangdian shop listing for Dex Flows.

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

/// Wangdian application identity and signing secret resolved for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Provider sid.
    pub sid: SecretString,
    /// Provider app key.
    pub app_key: SecretString,
    /// Provider app secret.
    pub app_secret: SecretString,
}

/// Per-request timeout and maximum body size used by the Wangdian queries.
pub struct Config {
    /// Wangdian API base URL, restricted to the documented production origin.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2097152 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://openapi.huice.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}
/// A validated Wangdian API binding, shared by its operations. Construction performs no network I/O.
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
        Self::bind_project(project, connection_name, None)
    }
    /// Resolve project credentials per call while routing signed requests through a supplied transport.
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
        let key = sdk::projectconfig::ConnectionKey::new("wangdian", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Wangdian connection is missing")?;
        if entry.provider != "wangdian" {
            return Err("Wangdian project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid Wangdian API base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Wangdian timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Wangdian response size setting")?
                }
                _ => return Err("unknown Wangdian setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid credential fields".into());
                }
                Ok(Credentials {
                    sid: SecretString::new(
                        fields
                            .get("sid")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Wangdian sid")?,
                    ),
                    app_key: SecretString::new(
                        fields
                            .get("app_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Wangdian app_key")?,
                    ),
                    app_secret: SecretString::new(
                        fields
                            .get("app_secret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Wangdian app_secret")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::build(config, Arc::new(provider), transport)?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::build(config, credentials, None)
    }
    fn build(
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
        if !config.base_url.is_empty()
            && sdk::providerhttp::validate_base_url(&config.base_url)?
                != "https://openapi.huice.com"
        {
            return Err(ValidationError::new(
                "Wangdian requires its documented HTTPS origin",
            ));
        }
        let http = match transport {
            Some(transport) => ProviderHttpClient::with_transport(transport, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Self::with_http_client(config.max_response_bytes, credentials, http)
    }
    /// Supply the transport used for Wangdian requests.
    pub fn with_http_client(
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Wangdian response limit must be positive",
            ));
        }
        Ok(Self {
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// List one page of enabled shops.
    pub fn list_shops(self: &Arc<Self>) -> ListShopsOperation {
        ListShopsOperation::new(self.clone())
    }
}
