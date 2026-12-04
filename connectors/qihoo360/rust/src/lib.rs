// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Qihoo360 text generation queries for Dex Flows.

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

/// Model identifier, per-request timeout and maximum body size used by the Qihoo360 queries.
pub struct Config {
    /// Provider model identifier. Empty selects `360zhinao/360zhinao-pro`.
    pub model: String,
    /// Maximum duration per API read. Defaults to 120 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2097152 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            model: "360zhinao/360zhinao-pro".into(),
            timeout: Duration::from_secs(120),
            max_response_bytes: 2097152,
        }
    }
}
/// A validated Qihoo360 API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    model: String,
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
        Self::from_project_with_transport(project, connection_name, None)
    }
    /// Load the project settings and use a caller-provided transport for fixture or proxy requests.
    pub fn from_project_with_transport(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Option<Arc<dyn ProviderHttpTransport>>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("qihoo360", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Qihoo360 connection is missing")?;
        if entry.provider != "qihoo360" {
            return Err("Qihoo360 project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "model" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "model" => {
                    config.model = value
                        .as_str()
                        .ok_or("invalid Qihoo360 model setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Qihoo360 timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Qihoo360 response size setting")?
                }
                _ => return Err("unknown Qihoo360 setting".into()),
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
                        .ok_or("Missing API key")?,
                ))
            }),
            None,
        )?;
        Ok(Self::with_transport(config, Arc::new(provider), transport)?)
    }
    /// Bind model settings to the fixed provider endpoint. Credentials are resolved for every call.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        Self::with_transport(config, credentials, None)
    }
    /// Bind a caller-supplied transport or use public HTTPS when omitted. A zero timeout or byte limit selects its manifest default.
    pub fn with_transport(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        transport: Option<Arc<dyn ProviderHttpTransport>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.model.is_empty() {
            config.model = defaults.model;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        if config.max_response_bytes > 16 << 20
            || config.model.len() > 128
            || !config
                .model
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'-' | b'_' | b'/'))
        {
            return Err(ValidationError::new(
                "Invalid model identifier or response size",
            ));
        }
        let http = match transport {
            Some(transport) => ProviderHttpClient::with_transport(transport, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Ok(Self {
            model: config.model,
            max_response_bytes: config.max_response_bytes,
            credentials,
            http,
        })
    }
    /// Generate bounded text using this connection's configured model.
    pub fn generate_text(self: &Arc<Self>) -> GenerateTextOperation {
        GenerateTextOperation(self.clone())
    }
    fn send(
        &self,
        call: &Call<'_>,
        input: &GenerateTextInput,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let key = account.reveal();
        if key.is_empty() || key.len() > 512 || !key.bytes().all(|b| (33..=126).contains(&b)) {
            return Err(FailureKind::Authentication);
        }
        let max_tokens = if input.max_output_tokens == 0 {
            1024
        } else {
            input.max_output_tokens
        };
        let payload = serde_json::json!({"model":self.model,"messages":[{"role":"user","content":input.prompt}],"stream":false,"max_tokens":max_tokens });
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://api.360.cn/v1/chat/completions",
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .header("Authorization", format!("Bearer {key}"))
        .body(payload.to_string().into_bytes());
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
