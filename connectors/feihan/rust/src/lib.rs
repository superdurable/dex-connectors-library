// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Feihan recharge order status for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Feihan project identifier, project password and signing secret resolved for each request.
#[derive(Clone)]
pub struct Credentials {
    /// A-prefixed project code issued by Feihan.
    pub project_id: String,
    /// Signing secret paired with the Feihan project.
    pub key_str: SecretString,
    /// Project password hashed before transmission.
    pub password: SecretString,
}

/// Per-request timeout and maximum body size used by the Feihan queries.
pub struct Config {
    /// Feihan API base URL. Defaults to the production HTTPS endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 262144 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api2.ofpay.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 262144,
        }
    }
}
/// A validated Feihan API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("feihan", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Feihan connection is missing")?;
        if entry.provider != "feihan" {
            return Err("Feihan project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid Feihan API base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Feihan timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Feihan response size setting")?
                }
                _ => return Err("unknown Feihan setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid Feihan credential fields".into());
                }
                let project_id = fields
                    .get("project_id")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Missing Feihan project ID")?
                    .to_owned();
                let password = SecretString::new(
                    fields
                        .get("password")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Feihan project password")?,
                );
                let key_str = SecretString::new(
                    fields
                        .get("key_str")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Feihan signing secret")?,
                );
                Ok(Credentials {
                    key_str,
                    project_id,
                    password,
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
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        let policy = if config.base_url.starts_with("http://") {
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
    /// Supply the transport used for Feihan requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Feihan response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read the current status of a Feihan recharge order.
    pub fn query_recharge_order(self: &Arc<Self>) -> QueryRechargeOrderOperation {
        QueryRechargeOrderOperation::new(self.clone())
    }
}
