// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! RabbitMQ queue metrics and bounded message publishing through the Management HTTP API.
#[rustfmt::skip]
mod generated_definitions;
mod fields;
mod publish_message;
mod queue_metrics;
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk as sdk;
pub use publish_message::*;
pub use queue_metrics::*;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpRequest};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// RabbitMQ Management API basic authentication credentials resolved for each attempt.
#[derive(Clone)]
pub struct Credentials {
    /// RabbitMQ account with management access to the requested virtual host.
    pub username: String,
    /// Private password for this RabbitMQ account.
    pub password: SecretString,
}

/// Endpoint, per-request timeout and maximum body size used by RabbitMQ requests.
pub struct Config {
    /// RabbitMQ API root for the workspace. HTTP is supported only for loopback tests.
    pub management_url: String,
    /// Maximum duration per API request. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            management_url: String::new(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated RabbitMQ API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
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
        let key = sdk::projectconfig::ConnectionKey::new("rabbitmq", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("RabbitMQ connection is missing")?;
        if entry.provider != "rabbitmq" {
            return Err("RabbitMQ project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "managementUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "managementUrl" => {
                    config.management_url = value
                        .as_str()
                        .ok_or("invalid RabbitMQ API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid RabbitMQ timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid RabbitMQ response size setting")?
                }
                _ => return Err("unknown RabbitMQ setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid RabbitMQ credential fields".into());
                }
                let username = fields
                    .get("username")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Missing RabbitMQ username")?
                    .into();
                let password = SecretString::new(
                    fields
                        .get("password")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing RabbitMQ password")?,
                );
                Ok(Credentials { username, password })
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
        let http = ProviderHttpClient::new(config.timeout, AddressPolicy::PrivateNetworkHttp)?;
        Self::with_http_client(
            &config.management_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for RabbitMQ requests.
    pub fn with_http_client(
        management_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(management_url)?;
        if url::Url::parse(&endpoint).is_err()
            || endpoint
                .split_once("://")
                .is_none_or(|(_, authority)| authority.contains(['/', '\\']))
        {
            return Err(ValidationError::new(
                "RabbitMQ management URL must be an origin",
            ));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "RabbitMQ response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Bind the queue metrics query to this client.
    pub fn get_queue_metrics(self: &Arc<Self>) -> GetQueueMetricsOperation {
        GetQueueMetricsOperation(self.clone())
    }
    /// Bind the exchange publish mutation to this client.
    pub fn publish_message(self: &Arc<Self>) -> PublishMessageOperation {
        PublishMessageOperation(self.clone())
    }
    fn request(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
    ) -> Result<ProviderHttpRequest, FailureKind> {
        let credential = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        if credential.username.is_empty()
            || credential.username.contains(':')
            || credential.password.reveal().is_empty()
            || !providerhttp::is_header_safe_credential(&credential.username)
            || !providerhttp::is_header_safe_credential(credential.password.reveal())
        {
            return Err(FailureKind::Authentication);
        }
        let basic = STANDARD.encode(format!(
            "{}:{}",
            credential.username,
            credential.password.reveal()
        ));
        Ok(
            ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Basic {basic}")),
        )
    }
}
fn valid_identity(value: &str) -> bool {
    !value.is_empty() && value.len() <= 255 && !value.chars().any(char::is_control)
}
fn path_segment(value: &str) -> String {
    let mut encoded = String::new();
    for byte in value.bytes() {
        if byte.is_ascii_alphanumeric() || b"-_.~$&+:=@".contains(&byte) {
            encoded.push(char::from(byte));
        } else {
            use std::fmt::Write;
            write!(encoded, "%{byte:02X}").expect("string formatting");
        }
    }
    encoded
}

#[cfg(test)]
mod tests {
    use super::*;
    use sdk::StaticCredentialProvider;
    #[test]
    fn configured_origin_and_queue_path_match_management_api() {
        for endpoint in [
            "",
            "https://broker.example/api",
            "https://broker.example/a/..",
            "https://guest@broker.example",
            "http://broker.example",
        ] {
            assert!(
                Client::new(
                    Config {
                        management_url: endpoint.into(),
                        ..Default::default()
                    },
                    Arc::new(StaticCredentialProvider::new(Default::default()))
                )
                .is_err()
            );
        }
        assert_eq!(
            path_segment("/测试 %?#"),
            "%2F%E6%B5%8B%E8%AF%95%20%25%3F%23"
        );
        assert_eq!(path_segment("a+$&=:@"), "a+$&=:@");
        for invalid in [
            "".to_owned(),
            "x\n".into(),
            "a\u{0085}".into(),
            "é".repeat(128),
        ] {
            assert!(!valid_identity(&invalid));
        }
        assert!(valid_identity(&"x".repeat(255)));
    }
}
