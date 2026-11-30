// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Youzan shop details queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse, ProviderHttpTransport,
};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private access token for the authorized shop.
#[derive(Clone)]
pub struct Credentials {
    /// Opaque shop access token obtained from Youzan Cloud.
    pub access_token: SecretString,
}

/// Per-request timeout and maximum body size used by the Youzan queries.
pub struct Config {
    /// API origin. An empty value selects the production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 65536 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://open.youzanyun.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}
/// A validated Youzan API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    origin: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("youzan", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Youzan connection is missing")?;
        if entry.provider != "youzan" {
            return Err("Youzan project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Youzan origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Youzan timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Youzan response size setting")?
                }
                _ => return Err("unknown Youzan setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Youzan credential fields".into());
                }
                Ok(Credentials {
                    access_token: SecretString::new(
                        fields
                            .get("accessToken")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Youzan access token")?,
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
        let policy = if origin.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, policy)?,
        };
        Self::with_http_client(&origin, config.max_response_bytes, credentials, http)
    }
    /// Bind a transport, a validated API origin, and a positive response size limit in bytes.
    pub fn with_http_client(
        origin: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(origin)?;
        if origin
            .split_once("://")
            .is_none_or(|(_, host)| host.contains('/'))
            || max_response_bytes == 0
        {
            return Err(ValidationError::new(
                "Invalid Youzan origin or response limit",
            ));
        }
        Ok(Self {
            origin,
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read the authorized shop identity.
    pub fn get_shop_basic(self: &Arc<Self>) -> GetShopBasicOperation {
        GetShopBasicOperation(self.clone())
    }
    fn lookup(&self, call: &Call<'_>) -> Result<ProviderHttpResponse, FailureKind> {
        let credentials = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let token = credentials.access_token.reveal();
        if token.is_empty() || token.len() > 4096 || !token.bytes().all(|b| (33..=126).contains(&b))
        {
            return Err(FailureKind::Authentication);
        }
        let query = providerhttp::encode_query_values(&std::collections::BTreeMap::from([(
            "access_token".into(),
            vec![token.into()],
        )]));
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/api/youzan.shop.basic.get/3.0.0?{query}", self.origin),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body(b"{}".to_vec());
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}
