// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Douyin mini app analytics queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpRequest};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// Douyin mini app identity and its private client secret, resolved together on each attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Nonsecret Douyin account identifier.
    pub client_key: String,
    /// Secret exchanged for a short-lived application token.
    pub client_secret: SecretString,
}
/// Per-request timeout and maximum body size used by the Douyin queries.
pub struct Config {
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(10),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Douyin API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    tokens: std::sync::Mutex<std::collections::HashMap<[u8; 32], CachedToken>>,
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
        let key = sdk::projectconfig::ConnectionKey::new("douyin", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Douyin connection is missing")?;
        if entry.provider != "douyin" {
            return Err("Douyin project connection provider differs".into());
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
                            .ok_or("invalid Douyin timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Douyin response size setting")?
                }
                _ => return Err("unknown Douyin setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Douyin credential fields".into());
                }
                Ok(Credentials {
                    client_key: fields
                        .get("clientKey")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing Douyin client_key")?
                        .to_owned(),
                    client_secret: SecretString::new(
                        fields
                            .get("clientSecret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing Douyin client_secret")?,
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
    /// Supply the reporting clock, positive response limit in bytes, credential source and HTTP transport.
    pub fn with_http_client(
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
            return Err(ValidationError::new(
                "Douyin response size must be positive",
            ));
        }
        Ok(Self {
            tokens: Default::default(),
            clock,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read aggregate mini app activity for one completed reporting day.
    pub fn get_behavior_summary(self: &Arc<Self>) -> GetBehaviorSummaryOperation {
        GetBehaviorSummaryOperation(self.clone())
    }
    fn account(&self, call: &Call<'_>) -> Result<Credentials, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        for value in [&account.client_key[..], account.client_secret.reveal()] {
            if value.is_empty()
                || value.len() > 1024
                || !value.bytes().all(|b| (33..=126).contains(&b))
            {
                return Err(FailureKind::Authentication);
            }
        }
        Ok(account)
    }
    fn token_for(&self, account: &Credentials) -> Result<String, operations::ReadFailure> {
        let fingerprint = account.fingerprint();
        let mut tokens = self.tokens.lock().expect("token cache poisoned");
        if let Some(cached) = tokens.get(&fingerprint)
            && (self.clock)() + Duration::from_secs(60) < cached.expires_at
        {
            return Ok(cached.value.clone());
        }
        let body = serde_json::json!({"client_key":account.client_key,"client_secret":account.client_secret.reveal(),"grant_type":"client_credential"});
        let request =
            ProviderHttpRequest::new("POST", "https://open.douyin.com/oauth/client_token/")
                .header("Content-Type", "application/json")
                .header("Accept", "application/json")
                .body(body.to_string().into_bytes());
        let (value, lifetime) = operations::decode_token(&self.exchange(request)?)?;
        tokens.insert(
            fingerprint,
            CachedToken {
                value: value.clone(),
                expires_at: (self.clock)() + Duration::from_secs(lifetime),
            },
        );
        Ok(value)
    }
    fn forget_token(&self, account: &Credentials, rejected: &str) {
        let key = account.fingerprint();
        let mut tokens = self.tokens.lock().expect("token cache poisoned");
        if tokens
            .get(&key)
            .is_some_and(|cached| cached.value == rejected)
        {
            tokens.remove(&key);
        }
    }
    fn exchange(
        &self,
        request: ProviderHttpRequest,
    ) -> Result<provider_fields::ProviderFields, operations::ReadFailure> {
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| operations::ReadFailure::availability())?;
        let status = response.status();
        if status != 200 {
            return Err(operations::ReadFailure::http(
                status,
                providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    (self.clock)(),
                ),
            ));
        }
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => {
                    operations::ReadFailure::too_large()
                }
                _ => operations::ReadFailure::availability(),
            })?;
        serde_json::from_str(&String::from_utf8_lossy(&body))
            .map_err(|_| operations::ReadFailure::protocol())
    }
}
struct CachedToken {
    value: String,
    expires_at: SystemTime,
}
impl Credentials {
    fn fingerprint(&self) -> [u8; 32] {
        use sha2::{Digest, Sha256};
        Sha256::new()
            .chain_update(self.client_key.as_bytes())
            .chain_update([0])
            .chain_update(self.client_secret.reveal().as_bytes())
            .finalize()
            .into()
    }
}
