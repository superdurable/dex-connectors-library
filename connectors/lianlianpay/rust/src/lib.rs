// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! LianLianPay payment status queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private application credentials resolved for each provider read.
#[derive(Clone)]
pub struct Credentials {
    /// Merchant identifier of 16 to 18 decimal digits.
    pub merchant_id: String,
    /// Unencrypted RSA private key in PKCS#1 or PKCS#8 PEM format.
    pub private_key: SecretString,
}

/// Per-request timeout and maximum body size used by the LianLianPay queries.
pub struct Config {
    /// API base URL. Empty selects the production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 262144 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://openapi.lianlianpay.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 262144,
        }
    }
}
/// A validated LianLianPay API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    timestamp_millis: fn() -> i64,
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
    /// Bind project settings and per-call credentials with an injected HTTP transport.
    pub fn from_project_with_transport(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Arc<dyn ProviderHttpTransport>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, Some(transport))
    }
    fn bind_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Option<Arc<dyn ProviderHttpTransport>>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("lianlianpay", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("LianLianPay connection is missing")?;
        if entry.provider != "lianlianpay" {
            return Err("LianLianPay project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid LianLian Pay endpoint")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid LianLianPay timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid LianLianPay response size setting")?
                }
                _ => return Err("unknown LianLianPay setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid LianLian Pay credential fields".into());
                }
                Ok(Credentials {
                    merchant_id: fields
                        .get("merchant_id")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing merchant ID")?
                        .into(),
                    private_key: SecretString::new(
                        fields
                            .get("private_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing RSA private key")?,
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
        transport: Option<Arc<dyn ProviderHttpTransport>>,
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
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(
                config.timeout,
                if config.base_url.starts_with("http://") {
                    AddressPolicy::PrivateNetworkHttp
                } else {
                    AddressPolicy::PublicHttps
                },
            )?,
        };
        Self::with_http_client(
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
            || {
                std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH)
                    .map(|elapsed| elapsed.as_millis() as i64)
                    .unwrap_or_else(|before| -(before.duration().as_millis() as i64))
            },
        )
    }
    /// Bind a validated API endpoint to a transport, response limit in bytes and Unix millisecond clock.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        timestamp_millis: fn() -> i64,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Invalid LianLianPay response size limit",
            ));
        }
        Ok(Self {
            base_url: sdk::providerhttp::validate_base_url(base_url)?,
            timestamp_millis,
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read the authorized payment status with the selected application's credentials.
    pub fn query_payment_status(self: &Arc<Self>) -> QueryPaymentStatusOperation {
        QueryPaymentStatusOperation(self.clone())
    }
}
