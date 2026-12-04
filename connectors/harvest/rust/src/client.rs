// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{self as sdk, CredentialProvider, SecretString, ValidationError};
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, validate_base_url};
use std::{sync::Arc, time::Duration};

/// Ordinary Harvest connection settings. Only the decimal account ID is required.
pub struct Config {
    /// Positive decimal account ID displayed alongside the Harvest personal access token.
    pub account_id: String,
    /// HTTPS API root. An empty value uses Harvest's public v2 endpoint.
    pub base_url: String,
    /// Duration of one request. Zero uses the manifest default.
    pub timeout: Duration,
    /// Maximum response body size in bytes. Zero uses the manifest default.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            account_id: String::new(),
            base_url: "https://api.harvestapp.com/v2".into(),
            timeout: Duration::from_secs(30),
            max_response_bytes: 4194304,
        }
    }
}

/// Provider client shared by Harvest queries and deletions. Credentials are resolved on each attempt.
pub struct Client {
    pub(crate) config: Config,
    pub(crate) credentials: Arc<dyn CredentialProvider<SecretString>>,
    pub(crate) http: ProviderHttpClient,
}
impl Client {
    pub(crate) fn account_request(
        &self,
        method: &str,
        path: &str,
        key: &SecretString,
    ) -> sdk::providerhttp::ProviderHttpRequest {
        sdk::providerhttp::ProviderHttpRequest::new(
            method,
            format!("{}{path}", self.config.base_url),
        )
        .header("Accept", "application/json")
        .header("Authorization", format!("Bearer {}", key.reveal()))
        .header("Harvest-Account-Id", &self.config.account_id)
        .header("User-Agent", "superdurable-harvest-connector")
    }
    /// Load the configured account and bind the private token source from a Dex project.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("harvest", name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Harvest connection is missing")?;
        if entry.provider != "harvest" {
            return Err("Harvest project connection provider differs".into());
        }
        let mut config = Config::default();
        for (field, value) in entry.configuration.to_json_object()? {
            match field.as_str() {
                "accountId" => {
                    config.account_id = value.as_str().ok_or("invalid Harvest account ID")?.into()
                }
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Harvest base URL")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_u64()
                            .filter(|n| *n <= i64::MAX as u64)
                            .ok_or("invalid Harvest timeout")?,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Harvest response limit")?
                }
                _ => return Err("unknown Harvest setting".into()),
            }
        }
        let credentials = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("invalid Harvest credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("api_key")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing Harvest API key")?,
                ))
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Validate the account settings and open a bounded, redirect-safe HTTP transport.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        let config = validate_config(config)?;
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Ok(Self {
            config,
            credentials,
            http,
        })
    }

    /// Bind the same account to a caller-supplied HTTP client for testing or a trusted gateway.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            config: validate_config(config)?,
            credentials,
            http,
        })
    }
}
fn validate_config(mut config: Config) -> Result<Config, ValidationError> {
    if config.account_id.is_empty()
        || config.account_id.len() > 19
        || config.account_id.starts_with('0')
        || !config.account_id.bytes().all(|b| b.is_ascii_digit())
    {
        return Err(ValidationError::new(
            "Harvest account ID must be a positive decimal ID",
        ));
    }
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
    config.base_url = validate_base_url(&config.base_url)?;
    Ok(config)
}
