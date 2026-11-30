// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! XiaoeTech store queries for Dex Flows.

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
    /// API client identifier.
    pub client_id: String,
    /// Private application key.
    pub secret_key: SecretString,
    /// Store application identifier.
    pub app_id: String,
}

/// Per-request timeout and maximum body size used by the XiaoeTech queries.
pub struct Config {
    /// API base URL. An empty value selects the XiaoeTech production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 4194304 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.xiaoe-tech.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 4194304,
        }
    }
}
/// A validated XiaoeTech API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    token: std::sync::Mutex<Option<operations::AccessToken>>,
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
        let key = sdk::projectconfig::ConnectionKey::new("xiaoetech", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("XiaoeTech connection is missing")?;
        if entry.provider != "xiaoetech" {
            return Err("XiaoeTech project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid XiaoeTech origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid XiaoeTech timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid XiaoeTech response size setting")?
                }
                _ => return Err("unknown XiaoeTech setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields
                    .keys()
                    .any(|k| !matches!(k.as_str(), "client_id" | "secret_key" | "app_id"))
                {
                    return Err("Unknown XiaoeTech credential field".into());
                }
                Ok(Credentials {
                    client_id: fields
                        .get("client_id")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing XiaoeTech client ID")?
                        .into(),
                    secret_key: SecretString::new(
                        fields
                            .get("secret_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing XiaoeTech client secret")?,
                    ),
                    app_id: fields
                        .get("app_id")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing application ID")?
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
        if !(1..=16 << 20).contains(&max_response_bytes) {
            return Err(ValidationError::new(
                "XiaoeTech response limit must be 1 to 16777216 bytes",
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
    /// Read the authorized root goods categories with the selected application's credentials.
    pub fn list_root_goods_categories(self: &Arc<Self>) -> ListRootGoodsCategoriesOperation {
        ListRootGoodsCategoriesOperation(self.clone())
    }
}
