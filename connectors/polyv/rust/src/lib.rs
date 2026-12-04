// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Polyv live channel queries for Dex Flows.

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
use std::{
    sync::Arc,
    time::{Duration, SystemTime, UNIX_EPOCH},
};

/// Polyv account identity and its private signing secret, resolved together on each attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Nonsecret Polyv account identifier.
    pub app_id: String,
    /// Secret used only to sign requests and reject reflected credentials.
    pub app_secret: SecretString,
}
/// Per-request timeout and maximum body size used by the Polyv queries.
pub struct Config {
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2097152 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}
/// A validated Polyv API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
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
        let key = sdk::projectconfig::ConnectionKey::new("polyv", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Polyv connection is missing")?;
        if entry.provider != "polyv" {
            return Err("Polyv project connection provider differs".into());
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
                            .ok_or("invalid Polyv timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Polyv response size setting")?
                }
                _ => return Err("unknown Polyv setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Polyv credential fields".into());
                }
                Ok(Credentials {
                    app_id: fields
                        .get("app_id")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing Polyv app_id")?
                        .to_owned(),
                    app_secret: SecretString::new(
                        fields
                            .get("app_secret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing Polyv app_secret")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::bind(config, Arc::new(provider), transport)?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::bind(config, credentials, None)
    }
    fn bind(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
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
            Arc::new(SystemTime::now),
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the signing clock, positive response limit in bytes, credential source and HTTP transport.
    pub fn with_http_client(
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new("Polyv response size must be positive"));
        }
        Ok(Self {
            clock,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// List live channel IDs available to the account.
    pub fn list_channels(self: &Arc<Self>) -> ListChannelsOperation {
        ListChannelsOperation(self.clone())
    }
    fn account(&self, call: &Call<'_>) -> Result<Credentials, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        for value in [&account.app_id[..], account.app_secret.reveal()] {
            if value.is_empty()
                || value.len() > 512
                || !value.bytes().all(|b| (33..=126).contains(&b))
            {
                return Err(FailureKind::Authentication);
            }
        }
        Ok(account)
    }
    fn list(&self, account: &Credentials) -> Result<ProviderHttpResponse, FailureKind> {
        let timestamp = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(delta) => delta.as_millis() as i128,
            Err(before) => -(before.duration().as_nanos().div_ceil(1_000_000) as i128),
        };
        let secret = account.app_secret.reveal();
        let signature = md5::compute(format!(
            "{secret}appId{}timestamp{timestamp}{secret}",
            account.app_id
        ));
        const QUERY_COMPONENT: &percent_encoding::AsciiSet = &percent_encoding::NON_ALPHANUMERIC
            .remove(b'-')
            .remove(b'.')
            .remove(b'_')
            .remove(b'~');
        let app_id = percent_encoding::utf8_percent_encode(&account.app_id, QUERY_COMPONENT);
        let url = format!(
            "https://api.polyv.net/live/v3/user/channels?appId={app_id}&sign={signature:X}&timestamp={timestamp}"
        );
        let request =
            providerhttp::ProviderHttpRequest::new("GET", url).header("Accept", "application/json");
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
