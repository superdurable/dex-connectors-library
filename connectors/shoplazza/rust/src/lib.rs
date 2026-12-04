// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Shoplazza store identity and currency metadata in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Per-request timeout and maximum body size used by the Shoplazza queries.
pub struct Config {
    /// Lowercase store system hostname ending in .myshoplaza.com. Required.
    pub shop_domain: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 262144 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            shop_domain: String::new(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 262144,
        }
    }
}
/// A validated Shoplazza API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call access tokens.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, None)
    }
    /// Resolve the same project settings and credentials using an injected HTTP transport.
    pub fn from_project_with_transport(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Arc<dyn providerhttp::ProviderHttpTransport>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, Some(transport))
    }
    fn bind_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Option<Arc<dyn providerhttp::ProviderHttpTransport>>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("shoplazza", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Shoplazza connection is missing")?;
        if entry.provider != "shoplazza" {
            return Err("Shoplazza project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "shopDomain" => {
                    config.shop_domain = value
                        .as_str()
                        .ok_or("invalid Shoplazza base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Shoplazza timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Shoplazza response size setting")?
                }
                _ => return Err("unknown Shoplazza setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("access_token")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Shoplazza access token")?,
                ))
            }),
            None,
        )?;
        Ok(Self::bind(config, Arc::new(provider), transport)?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        Self::bind(config, credentials, None)
    }
    fn bind(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        transport: Option<Arc<dyn providerhttp::ProviderHttpTransport>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let http = match transport {
            Some(transport) => ProviderHttpClient::with_transport(transport, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Self::with_http_client(
            &config.shop_domain,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Shoplazza requests.
    pub fn with_http_client(
        shop_domain: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let label = shop_domain.strip_suffix(".myshoplaza.com").unwrap_or("");
        if !(1..=63).contains(&label.len())
            || label.starts_with('-')
            || label.ends_with('-')
            || !label
                .bytes()
                .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'-')
        {
            return Err(ValidationError::new("Invalid Shoplazza system domain"));
        }
        let endpoint = format!("https://{shop_domain}");
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Shoplazza response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read the connected store’s identity and billing currency.
    pub fn get_shop(self: &Arc<Self>) -> GetShopOperation {
        GetShopOperation(self.clone())
    }
    fn resolve_token(&self, call: &Call<'_>) -> Result<SecretString, &'static str> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| "connection credentials are unavailable")?;
        let value = account.reveal();
        if value.is_empty() || value.len() > 2048 || !value.bytes().all(|b| (33..127).contains(&b))
        {
            return Err("connection credentials are invalid");
        }
        Ok(account)
    }
    fn send(&self, token: &SecretString) -> Result<ProviderHttpResponse, FailureKind> {
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/openapi/2027-01/shop?fields=id&fields=name&fields=domain&fields=currency",
                self.endpoint
            ),
        )
        .header("Accept", "application/json")
        .header("Access-Token", token.reveal());
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
