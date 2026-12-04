// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Contentful published entries, assets, content types, spaces and locales in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Per-request timeout and maximum body size used by the Contentful queries.
pub struct Config {
    /// Contentful API base URL for the Content Delivery API. Blank selects the public API.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2097152 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://cdn.contentful.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2097152,
        }
    }
}
/// A validated Contentful API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call delivery tokens.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("contentful", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Contentful connection is missing")?;
        if entry.provider != "contentful" {
            return Err("Contentful project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Contentful base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Contentful timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Contentful response size setting")?
                }
                _ => return Err("unknown Contentful setting".into()),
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
                        .get("delivery_token")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Contentful delivery token")?,
                ))
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let base = providerhttp::validate_base_url(if config.base_url.is_empty() {
            &defaults.base_url
        } else {
            &config.base_url
        })?;
        let policy = if base.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(&base, config.max_response_bytes, credentials, http)
    }
    /// Supply the transport used for Contentful requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Contentful response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read a published entry.
    pub fn get_entry(self: &Arc<Self>) -> GetEntryOperation {
        GetEntryOperation(self.clone())
    }
    /// List one page of published entries.
    pub fn list_entries(self: &Arc<Self>) -> ListEntriesOperation {
        ListEntriesOperation(self.clone())
    }
    /// Read a published asset.
    pub fn get_asset(self: &Arc<Self>) -> GetAssetOperation {
        GetAssetOperation(self.clone())
    }
    /// List one page of published assets.
    pub fn list_assets(self: &Arc<Self>) -> ListAssetsOperation {
        ListAssetsOperation(self.clone())
    }
    /// Read a published content type.
    pub fn get_content_type(self: &Arc<Self>) -> GetContentTypeOperation {
        GetContentTypeOperation(self.clone())
    }
    /// List one page of content types.
    pub fn list_content_types(self: &Arc<Self>) -> ListContentTypesOperation {
        ListContentTypesOperation(self.clone())
    }
    /// Read the space metadata.
    pub fn get_space(self: &Arc<Self>) -> GetSpaceOperation {
        GetSpaceOperation(self.clone())
    }
    /// List one page of environment locales.
    pub fn list_locales(self: &Arc<Self>) -> ListLocalesOperation {
        ListLocalesOperation(self.clone())
    }
    fn resolve_token(&self, call: &Call<'_>) -> Result<SecretString, &'static str> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| "connection credentials are unavailable")?;
        let value = account.reveal();
        if !providerhttp::is_header_safe_credential(value) {
            return Err("connection credentials are invalid");
        }
        Ok(account)
    }
    fn send(&self, token: &SecretString, path: &str) -> Result<ProviderHttpResponse, FailureKind> {
        let value = token.reveal();
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("User-Agent", "superdurable-contentful/0.1")
                .header("Authorization", format!("Bearer {value}"));
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
