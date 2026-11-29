// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Enlvon electricity policy queries for Dex Flows.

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

/// Per-request timeout and maximum body size used by the Enlvon queries.
pub struct Config {
    /// Official HTTPS origin. Blank selects the provider default.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2097152 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: String::new(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}
/// A validated Enlvon API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("enlvon", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Enlvon connection is missing")?;
        if entry.provider != "enlvon" {
            return Err("Enlvon project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid provider origin")?.to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Enlvon timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Enlvon response size setting")?
                }
                _ => return Err("unknown Enlvon setting".into()),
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
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Enlvon requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = match base_url {
            "" | "https://enlvon.com" | "https://enlvon.com/" => "https://enlvon.com".to_owned(),
            _ => return Err(ValidationError::new("Invalid Enlvon provider origin")),
        };
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Enlvon response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Search electricity policy cards.
    pub fn search_policies(self: &Arc<Self>) -> SearchPoliciesOperation {
        SearchPoliciesOperation(self.clone())
    }
    fn token(&self, call: &Call<'_>) -> Result<SecretString, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let value = account.reveal();
        if value.is_empty()
            || !value.starts_with("enl_")
            || value.len() > 2048
            || !value.bytes().all(|b| (33..=126).contains(&b))
        {
            return Err(FailureKind::Authentication);
        }
        Ok(account)
    }

    fn lookup(
        &self,
        input: &SearchPoliciesInput,
        token: &str,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let mut parameters = form_urlencoded::Serializer::new(String::new());
        parameters.append_pair("q", &input.query);
        if input.top_k > 0 {
            parameters.append_pair("top_k", &input.top_k.to_string());
        }
        let query = parameters.finish().replace('*', "%2A").replace("%7E", "~");
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}/api/search?{query}", self.endpoint),
        )
        .header("X-Api-Key", token)
        .header("Accept", "application/json");
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
