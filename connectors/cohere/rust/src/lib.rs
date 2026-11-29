// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Generate text, embed inputs and rank documents using Cohere in Dex Flows.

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

/// Per-request timeout and maximum body size used by the Cohere queries.
pub struct Config {
    /// Cohere API root. Blank uses the public Cohere endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 30 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 4194304 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.cohere.com".into(),
            timeout: Duration::from_secs(30),
            max_response_bytes: 4194304,
        }
    }
}
/// A validated Cohere API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call API keys.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("cohere", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Cohere connection is missing")?;
        if entry.provider != "cohere" {
            return Err("Cohere project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Cohere base URL")?.to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Cohere timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Cohere response size setting")?
                }
                _ => return Err("unknown Cohere setting".into()),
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
                        .get("api_key")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Cohere API key")?,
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
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let base = providerhttp::validate_base_url(&config.base_url)?;
        let policy = if base.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(&base, config.max_response_bytes, credentials, http)
    }
    /// Supply the transport used for Cohere requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Cohere response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Generate one reply to a text conversation.
    pub fn chat(self: &Arc<Self>) -> ChatOperation {
        ChatOperation(self.clone())
    }
    /// Embed a batch of texts as ordered vectors.
    pub fn embed(self: &Arc<Self>) -> EmbedOperation {
        EmbedOperation(self.clone())
    }
    /// Rank input documents by relevance to a query.
    pub fn rerank(self: &Arc<Self>) -> RerankOperation {
        RerankOperation(self.clone())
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
    fn send(
        &self,
        token: &SecretString,
        path: &str,
        body: Vec<u8>,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let request =
            providerhttp::ProviderHttpRequest::new("POST", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Content-Type", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()))
                .body(body);
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
