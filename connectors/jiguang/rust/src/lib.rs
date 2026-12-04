// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! JPush application tag queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// JPush credentials resolved for each API request.
#[derive(Clone)]
pub struct Credentials {
    /// Application key used as the Basic authentication username.
    pub app_key: String,
    /// Secret assigned to the application.
    pub master_secret: SecretString,
}
/// Endpoint, per-request timeout and maximum body size used by the Jiguang queries.
pub struct Config {
    /// Jiguang HTTP endpoint. Plain HTTP requires a private or loopback address.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 65536 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://device.jpush.cn".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}
/// A validated Jiguang API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("jiguang", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Jiguang connection is missing")?;
        if entry.provider != "jiguang" {
            return Err("Jiguang project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Jiguang API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Jiguang timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Jiguang response size setting")?
                }
                _ => return Err("unknown Jiguang setting".into()),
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
                    app_key: fields
                        .get("appKey")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing appKey")?
                        .into(),
                    master_secret: SecretString::new(
                        fields
                            .get("masterSecret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing masterSecret")?,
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
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config
            .base_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Jiguang requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if endpoint
            .split_once("://")
            .is_none_or(|(_, host)| host.contains('/'))
        {
            return Err(ValidationError::new("JPush base URL must be a host root"));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Jiguang response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read the application tag names in provider order.
    pub fn list_application_tags(self: &Arc<Self>) -> ListApplicationTagsOperation {
        ListApplicationTagsOperation(self.clone())
    }
    fn send(&self, call: &Call<'_>, path: &str) -> Result<ProviderHttpResponse, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        if account.app_key.is_empty()
            || account.app_key.len() > 128
            || !account
                .app_key
                .bytes()
                .all(|b| (33..=126).contains(&b) && b != b':')
            || account.master_secret.reveal().is_empty()
        {
            return Err(FailureKind::Authentication);
        }
        let basic = STANDARD.encode(format!(
            "{}:{}",
            account.app_key,
            account.master_secret.reveal()
        ));
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Basic {basic}"));
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}
