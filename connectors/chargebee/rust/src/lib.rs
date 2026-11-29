// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Chargebee subscription, customer, invoice and event metadata in Dex Flows.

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
use std::{sync::Arc, time::Duration};

/// Per-request timeout and maximum body size used by the Chargebee queries.
pub struct Config {
    /// Chargebee API base URL including the API version path. Required for each site.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: String::new(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Chargebee API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call API keys.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("chargebee", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Chargebee connection is missing")?;
        if entry.provider != "chargebee" {
            return Err("Chargebee project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Chargebee base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Chargebee timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Chargebee response size setting")?
                }
                _ => return Err("unknown Chargebee setting".into()),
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
                        .ok_or("Missing Chargebee API key")?,
                ))
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let base = providerhttp::validate_base_url(&config.base_url)?;
        let policy = if base.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(&base, config.max_response_bytes, credentials, http)
    }
    /// Supply the transport used for Chargebee requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Chargebee response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read one subscription by its Chargebee ID.
    pub fn get_subscription(self: &Arc<Self>) -> GetSubscriptionOperation {
        GetSubscriptionOperation(self.clone())
    }
    /// List a page of subscription metadata.
    pub fn list_subscriptions(self: &Arc<Self>) -> ListSubscriptionsOperation {
        ListSubscriptionsOperation(self.clone())
    }
    /// Read one customer by its Chargebee ID.
    pub fn get_customer(self: &Arc<Self>) -> GetCustomerOperation {
        GetCustomerOperation(self.clone())
    }
    /// List a page of customer metadata.
    pub fn list_customers(self: &Arc<Self>) -> ListCustomersOperation {
        ListCustomersOperation(self.clone())
    }
    /// Read one invoice by its Chargebee ID.
    pub fn get_invoice(self: &Arc<Self>) -> GetInvoiceOperation {
        GetInvoiceOperation(self.clone())
    }
    /// List a page of invoice metadata.
    pub fn list_invoices(self: &Arc<Self>) -> ListInvoicesOperation {
        ListInvoicesOperation(self.clone())
    }
    /// Read one event by its Chargebee ID.
    pub fn get_event(self: &Arc<Self>) -> GetEventOperation {
        GetEventOperation(self.clone())
    }
    /// List a page of event metadata.
    pub fn list_events(self: &Arc<Self>) -> ListEventsOperation {
        ListEventsOperation(self.clone())
    }
    fn resolve_token(&self, call: &Call<'_>) -> Result<SecretString, &'static str> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| "connection credentials are unavailable")?;
        let value = account.reveal();
        if value.contains(':') || !providerhttp::is_header_safe_credential(value) {
            return Err("connection credentials are invalid");
        }
        Ok(account)
    }
    fn send(&self, token: &SecretString, path: &str) -> Result<ProviderHttpResponse, FailureKind> {
        let value = token.reveal();
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Basic {}", basic_payload(value)));
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}

fn basic_payload(key: &str) -> String {
    use base64::Engine;
    base64::engine::general_purpose::STANDARD.encode(format!("{key}:"))
}
