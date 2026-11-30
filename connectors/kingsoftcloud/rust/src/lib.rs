// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! KingsoftCloud IAM user queries for Dex Flows.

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
    /// Access key ID from the KingsoftCloud developer console.
    pub access_key_id: SecretString,
    /// Private application key.
    pub secret_access_key: SecretString,
}

/// Per-request timeout and maximum body size used by the KingsoftCloud queries.
pub struct Config {
    /// API base URL. An empty value selects the KingsoftCloud production endpoint.
    pub base_url: String,
    /// Signing region. Empty selects cn-beijing-6.
    pub region: String,
    /// Signing service. Empty selects iam.
    pub service: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 262144 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://iam.api.ksyun.com".into(),
            region: "cn-beijing-6".into(),
            service: "iam".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 262144,
        }
    }
}
/// A validated KingsoftCloud API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    clock: fn() -> std::time::SystemTime,
    region: String,
    service: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("kingsoftcloud", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("KingsoftCloud connection is missing")?;
        if entry.provider != "kingsoftcloud" {
            return Err("KingsoftCloud project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "region" | "service" => {
                    let scope = value
                        .as_str()
                        .ok_or("Invalid Kingsoft Cloud signing scope")?;
                    if name == "region" {
                        config.region = scope.to_owned();
                    } else {
                        config.service = scope.to_owned();
                    }
                }
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid KingsoftCloud origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid KingsoftCloud timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid KingsoftCloud response size setting")?
                }
                _ => return Err("unknown KingsoftCloud setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid KingsoftCloud credential fields".into());
                }
                Ok(Credentials {
                    access_key_id: SecretString::new(
                        fields
                            .get("access_key_id")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Kingsoft Cloud access key ID")?,
                    ),
                    secret_access_key: SecretString::new(
                        fields
                            .get("secret_access_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Kingsoft Cloud secret access key")?,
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
        if config.region.is_empty() {
            config.region = defaults.region;
        }
        if config.service.is_empty() {
            config.service = defaults.service;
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
    /// Bind a validated endpoint, scope, response limit, transport and signing clock.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        clock: fn() -> std::time::SystemTime,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(&config.base_url)?;
        if config.max_response_bytes == 0 || config.region.is_empty() || config.service.is_empty() {
            return Err(ValidationError::new(
                "Invalid Kingsoft Cloud signing scope or response limit",
            ));
        }
        Ok(Self {
            credentials,
            http,
            clock,
            base_url: origin.trim_end_matches('/').into(),
            region: config.region,
            service: config.service,
            max_response_bytes: config.max_response_bytes,
        })
    }
    /// Read one IAM user page with the selected application's credentials.
    pub fn list_users(self: &Arc<Self>) -> ListUsersOperation {
        ListUsersOperation(self.clone())
    }
}
