// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Volcengine ECS regions for Dex Flows.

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

/// Volcengine application identity and signing secret resolved for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Provider access key id.
    pub access_key_id: SecretString,
    /// Provider secret access key.
    pub secret_access_key: SecretString,
}

/// Per-request timeout and maximum body size used by the Volcengine queries.
pub struct Config {
    /// Volcengine API base URL, for region queries.
    pub base_url: String,
    /// Signing region. Defaults to cn-beijing.
    pub region: String,
    /// Signing service. Defaults to ecs.
    pub service: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 262144 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://ecs.cn-beijing.volcengineapi.com".into(),
            region: "cn-beijing".into(),
            service: "ecs".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 262144,
        }
    }
}
/// A validated Volcengine API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    region: String,
    service: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("volcengine", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Volcengine connection is missing")?;
        if entry.provider != "volcengine" {
            return Err("Volcengine project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "region" | "service" => {
                    let scope = value.as_str().ok_or("Invalid Volcengine signing scope")?;
                    if !scope.is_empty() {
                        if name == "region" {
                            config.region = scope.to_owned();
                        } else {
                            config.service = scope.to_owned();
                        }
                    }
                }
                "baseUrl" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("Invalid Volcengine API base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Volcengine timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Volcengine response size setting")?
                }
                _ => return Err("unknown Volcengine setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Volcengine credential fields".into());
                }
                Ok(Credentials {
                    access_key_id: SecretString::new(
                        fields
                            .get("access_key_id")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing access_key_id")?,
                    ),
                    secret_access_key: SecretString::new(
                        fields
                            .get("secret_access_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing secret_access_key")?,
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
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        if config.region.is_empty() {
            config.region = defaults.region;
        }
        if config.service.is_empty() {
            config.service = defaults.service;
        }
        Self::with_http_client(
            &config.region,
            &config.service,
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Volcengine requests.
    pub fn with_http_client(
        region: &str,
        service: &str,
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        for scope in [region, service] {
            if scope.is_empty()
                || scope.len() > 64
                || !scope
                    .bytes()
                    .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-' || b == b'_')
            {
                return Err(ValidationError::new("Invalid Volcengine signing scope"));
            }
        }
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Volcengine response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            region: region.into(),
            service: service.into(),
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// List the ECS regions returned by Volcengine.
    pub fn describe_regions(self: &Arc<Self>) -> DescribeRegionsOperation {
        DescribeRegionsOperation::new(self.clone())
    }
}
