// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Dedao task status queries for Dex Flows.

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

/// Paired Get Note OpenAPI secrets resolved together for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Secret API key issued to the application.
    pub api_key: SecretString,
    /// Secret client ID belonging to that same application.
    pub client_id: SecretString,
}

/// Per-request timeout and maximum body size used by the Dedao queries.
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
/// A validated Dedao API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("dedao", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Dedao connection is missing")?;
        if entry.provider != "dedao" {
            return Err("Dedao project connection provider differs".into());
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
                            .ok_or("invalid Dedao timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Dedao response size setting")?
                }
                _ => return Err("unknown Dedao setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid credential fields".into());
                }
                Ok(Credentials {
                    api_key: SecretString::new(
                        fields
                            .get("apiKey")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing API key")?,
                    ),
                    client_id: SecretString::new(
                        fields
                            .get("clientID")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing client ID")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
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
            "https://openapi.biji.com",
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Dedao requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
            return Err(ValidationError::new(
                "Dedao response limit must be between 1 byte and 16 MiB",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read the status of an existing note-save task.
    pub fn get_note_task_status(self: &Arc<Self>) -> GetNoteTaskStatusOperation {
        GetNoteTaskStatusOperation(self.clone())
    }
    fn send(&self, call: &Call<'_>, task_id: &str) -> Result<ProviderHttpResponse, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        if ![account.api_key.reveal(), account.client_id.reveal()]
            .iter()
            .all(|secret| {
                !secret.is_empty()
                    && secret.len() <= 1024
                    && secret.bytes().all(|b| (33..=126).contains(&b))
            })
        {
            return Err(FailureKind::Authentication);
        }
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/open/api/v1/resource/note/task/progress", self.endpoint),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .header("Authorization", account.api_key.reveal())
        .header("X-Client-Id", account.client_id.reveal())
        .body(serde_json::json!({"task_id":task_id}).to_string());
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
