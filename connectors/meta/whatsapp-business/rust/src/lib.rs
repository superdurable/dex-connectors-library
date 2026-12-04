// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! WhatsApp Business phone-number queries for Dex Flows.
#[rustfmt::skip]
mod generated_definitions;
mod credentials;
mod fields;
mod messages;
mod phone_numbers;
pub use credentials::Credentials;
use dex_connectors_sdk as sdk;
pub use messages::*;
pub use phone_numbers::*;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, ValidationError};
use std::{sync::Arc, time::Duration};

/// Endpoint, per-request timeout and maximum body size used by WhatsApp Business requests.
pub struct Config {
    /// WhatsApp Business API root. Defaults to the official server API origin.
    pub base_url: String,
    /// Maximum duration per API request. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://graph.facebook.com/v25.0".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated WhatsApp Business API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("whatsapp-business", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("WhatsApp Business connection is missing")?;
        if entry.provider != "whatsapp-business" {
            return Err("WhatsApp Business project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid WhatsApp Business API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid WhatsApp Business timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid WhatsApp Business response size setting")?
                }
                _ => return Err("unknown WhatsApp Business setting".into()),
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
    /// Supply the transport used for WhatsApp Business requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "WhatsApp Business response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Bind the phone-number list Query to this client.
    pub fn list_phone_numbers(self: &Arc<Self>) -> ListPhoneNumbersOperation {
        ListPhoneNumbersOperation(self.clone())
    }
    /// Bind the plain-text message Mutation to this client.
    pub fn send_text_message(self: &Arc<Self>) -> SendTextMessageOperation {
        SendTextMessageOperation(self.clone())
    }
    /// Bind the approved template message Mutation to this client.
    pub fn send_template_message(self: &Arc<Self>) -> SendTemplateMessageOperation {
        SendTemplateMessageOperation(self.clone())
    }
}
