// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Bocha public web queries for Dex Flows.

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

/// Per-request timeout and maximum body size used by the Bocha queries.
pub struct Config {
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Bocha API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("bocha", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Bocha connection is missing")?;
        if entry.provider != "bocha" {
            return Err("Bocha project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Bocha timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Bocha response size setting")?
                }
                _ => return Err("unknown Bocha setting".into()),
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
                        .get("apiKey")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing token")?,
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
        let http = ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?;
        Self::with_http_client(
            "https://api.bochaai.com",
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Bocha requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = match base_url {
            "" | "https://api.bochaai.com" | "https://api.bochaai.com/" => {
                "https://api.bochaai.com".to_owned()
            }
            _ => return Err(ValidationError::new("Invalid Bocha provider origin")),
        };
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
            return Err(ValidationError::new(
                "Bocha response limit must be between 1 byte and 16 MiB",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Search ranked public web pages.
    pub fn search_web(self: &Arc<Self>) -> SearchWebOperation {
        SearchWebOperation(self.clone())
    }
    fn token(&self, call: &Call<'_>) -> Result<SecretString, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let value = account.reveal();
        if value.is_empty() || value.len() > 1024 || !value.bytes().all(|b| (33..=126).contains(&b))
        {
            return Err(FailureKind::Authentication);
        }
        Ok(account)
    }

    fn lookup(
        &self,
        input: &SearchWebInput,
        token: &str,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let body = serde_json::json!({"query":input.query,"count":5,"summary":false});
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/v1/web-search", self.endpoint),
        )
        .header("Authorization", format!("Bearer {token}"))
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body(body.to_string().into_bytes());
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
