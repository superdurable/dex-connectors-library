// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Gemini content generation and File Search store operations and their native Dex Step factories.

#[rustfmt::skip]
mod generated_definitions;
mod generation;
pub use generation::*;
mod stores;
mod writes;
pub use stores::*;
pub use writes::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpRequest};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// API key resolved at Execute time.
#[derive(Clone)]
pub struct Credentials {
    /// Google AI Studio API key sent in the X-Goog-Api-Key header.
    pub api_key: SecretString,
}

/// Ordinary settings for Gemini File Search requests.
pub struct Config {
    /// Default model ID for generation. Blank uses the manifest default.
    pub model: String,
    /// Base URL including the API version. Blank selects Google's v1beta endpoint.
    pub endpoint: String,
    /// Response body limit in bytes. Zero selects the manifest default.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            model: "gemini-3.5-flash-lite".into(),
            endpoint: "https://generativelanguage.googleapis.com/v1beta".into(),
            max_response_bytes: 8_388_608,
        }
    }
}

/// Validated provider binding shared by File Search Steps.
pub struct Client {
    model: String,
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a named Gemini project connection and resolve its current credential on every read.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("gemini", name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Gemini project connection missing")?;
        if entry.provider != "google" {
            return Err("Gemini connection provider differs".into());
        }
        let mut config = Config::default();
        for (field, value) in entry.configuration.to_json_object()? {
            match field.as_str() {
                "model" => config.model = value.as_str().ok_or("invalid Gemini model")?.into(),
                "endpoint" => {
                    config.endpoint = value.as_str().ok_or("invalid Gemini endpoint")?.to_owned()
                }
                "maxResponseBytes" if value.as_str() == Some("") => {}
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|limit| usize::try_from(limit).ok())
                        .ok_or("invalid Gemini body limit")?
                }
                _ => return Err("invalid Gemini connection setting".into()),
            }
        }
        let credentials = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("invalid Gemini credentials".into());
                }
                Ok(Credentials {
                    api_key: SecretString::new(
                        fields
                            .get("api_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing Gemini API key")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }
    /// Open the provider HTTP transport. Plain HTTP is allowed only on loopback.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let policy = if config.endpoint.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        Self::with_http_client(
            config,
            credentials,
            ProviderHttpClient::new(Duration::from_secs(270), policy)?,
        )
    }
    /// Use an injected provider HTTP client with the same configuration and credential validation.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let endpoint = providerhttp::validate_base_url(if config.endpoint.is_empty() {
            &defaults.endpoint
        } else {
            &config.endpoint
        })?;
        let model = match config.model.trim() {
            "" => defaults.model,
            value => generation::model_id(value)
                .ok_or_else(|| ValidationError::new("Invalid Gemini model ID"))?
                .to_owned(),
        };
        Ok(Self {
            model,
            endpoint,
            max_response_bytes: if config.max_response_bytes == 0 {
                defaults.max_response_bytes
            } else {
                config.max_response_bytes
            },
            credentials,
            http,
        })
    }
    pub(crate) fn provider_request(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
    ) -> Result<ProviderHttpRequest, FailureKind> {
        let credential = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let key = credential.api_key.reveal();
        if key.is_empty() || !key.bytes().all(|b| (33..=126).contains(&b)) {
            return Err(FailureKind::Authentication);
        }
        Ok(
            ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("X-Goog-Api-Key", key),
        )
    }
    /// Generate a model response from text turns and optional structured-output settings.
    pub fn generate_content(self: &Arc<Self>) -> GenerateContentOperation {
        GenerateContentOperation(self.clone())
    }
    /// Create a File Search store with bounded sends.
    pub fn create_file_search_store(self: &Arc<Self>) -> CreateFileSearchStoreOperation {
        CreateFileSearchStoreOperation(self.clone())
    }
    /// Delete a store, optionally including its documents.
    pub fn delete_file_search_store(self: &Arc<Self>) -> DeleteFileSearchStoreOperation {
        DeleteFileSearchStoreOperation(self.clone())
    }
    /// List a page of stores on this connection.
    pub fn list_file_search_stores(self: &Arc<Self>) -> ListFileSearchStoresOperation {
        ListFileSearchStoresOperation(self.clone())
    }
    /// Look up one store by its provider resource name.
    pub fn get_file_search_store(self: &Arc<Self>) -> GetFileSearchStoreOperation {
        GetFileSearchStoreOperation(self.clone())
    }
}
