// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! WeCom group robot and application messaging for Dex Flows.
#[rustfmt::skip]
mod generated_definitions;
mod access_token;
mod send_application_message;
pub use send_application_message::*;
mod application_message;
pub use application_message::SendApplicationMessageInput;
mod credentials;
mod fields;
mod reply;
mod send_group_robot_message;
pub use credentials::Credentials;
use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, ValidationError};
pub use send_group_robot_message::*;
use std::{sync::Arc, time::Duration};

/// Endpoint, per-request timeout and maximum body size used by WeCom requests.
pub struct Config {
    /// WeCom API root. Defaults to the official server API origin.
    pub base_url: String,
    /// Maximum duration per API request. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 256 KiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://qyapi.weixin.qq.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 1 << 18,
        }
    }
}
/// A validated WeCom API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    access_tokens: access_token::AccessTokens,
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("wecom", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("WeCom connection is missing")?;
        if entry.provider != "wecom" {
            return Err("WeCom project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid WeCom API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid WeCom timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid WeCom response size setting")?
                }
                _ => return Err("unknown WeCom setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(credentials::decode),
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
        let http = ProviderHttpClient::new(config.timeout, AddressPolicy::PrivateNetworkHttp)?;
        Self::with_http_client(
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for WeCom requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "WeCom response limit must be positive",
            ));
        }
        Ok(Self {
            access_tokens: Default::default(),
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Bind a self-built application send to this connection.
    pub fn send_application_message(self: &Arc<Self>) -> SendApplicationMessageOperation {
        SendApplicationMessageOperation(self.clone())
    }

    /// Bind a group robot post to this connection.
    pub fn send_group_robot_message(self: &Arc<Self>) -> SendGroupRobotMessageOperation {
        SendGroupRobotMessageOperation(self.clone())
    }
}
