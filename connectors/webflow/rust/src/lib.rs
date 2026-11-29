// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Webflow CMS collections and staged or published items in Dex Flows.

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

/// Per-request timeout and maximum body size used by the Webflow queries.
pub struct Config {
    /// Webflow API base URL including the API version path. Blank selects the public API.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2097152 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.webflow.com/v2".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2097152,
        }
    }
}
/// A validated Webflow API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call site tokens.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("webflow", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Webflow connection is missing")?;
        if entry.provider != "webflow" {
            return Err("Webflow project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Webflow base URL")?.to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Webflow timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Webflow response size setting")?
                }
                _ => return Err("unknown Webflow setting".into()),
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
                        .get("site_token")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Webflow site token")?,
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
    /// Supply the transport used for Webflow requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Webflow response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// List CMS collections in a site.
    pub fn list_collections(self: &Arc<Self>) -> ListCollectionsOperation {
        ListCollectionsOperation(self.clone())
    }
    /// Read a CMS collection and its schema.
    pub fn get_collection(self: &Arc<Self>) -> GetCollectionOperation {
        GetCollectionOperation(self.clone())
    }
    /// List a page of staged CMS items.
    pub fn list_collection_items(self: &Arc<Self>) -> ListCollectionItemsOperation {
        ListCollectionItemsOperation(self.clone())
    }
    /// Read a staged CMS item.
    pub fn get_collection_item(self: &Arc<Self>) -> GetCollectionItemOperation {
        GetCollectionItemOperation(self.clone())
    }
    /// List a page of published CMS items.
    pub fn list_live_collection_items(self: &Arc<Self>) -> ListLiveCollectionItemsOperation {
        ListLiveCollectionItemsOperation(self.clone())
    }
    /// Read a published CMS item.
    pub fn get_live_collection_item(self: &Arc<Self>) -> GetLiveCollectionItemOperation {
        GetLiveCollectionItemOperation(self.clone())
    }
    fn resolve_token(&self, call: &Call<'_>) -> Result<SecretString, &'static str> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| "connection credentials are unavailable")?;
        let value = account.reveal();
        if value.is_empty() || !value.bytes().all(|b| (33..=126).contains(&b)) {
            return Err("connection credential is invalid");
        }
        Ok(account)
    }
    fn send(&self, token: &SecretString, path: &str) -> Result<ProviderHttpResponse, FailureKind> {
        let value = token.reveal();
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("User-Agent", "superdurable-webflow/0.1")
                .header("Authorization", format!("Bearer {value}"));
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
