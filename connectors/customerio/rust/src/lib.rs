// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Customerio customer and campaign queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;

mod models;
mod operations;
mod provider_fields;
mod responses;
pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpRequest, ProviderHttpResponse,
};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// The private API key resolved for each attempt of the named connection.
pub type Credentials = SecretString;

/// Endpoint, per-request timeout and maximum body size used by the Customerio queries.
pub struct Config {
    /// Customerio API root for the workspace. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.customer.io".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1 << 20,
        }
    }
}
/// A validated Customerio API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call private key.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("customerio", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Customerio connection is missing")?;
        if entry.provider != "customerio" {
            return Err("Customerio project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Customerio API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Customerio timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Customerio response size setting")?
                }
                _ => return Err("unknown Customerio setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Customerio credential fields".into());
                }
                fields
                    .get("privateKey")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Customerio private API key".into())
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
    /// Supply the transport used for Customerio requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?
            .trim_end_matches('/')
            .to_owned();
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Customerio response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Look up workspace customer IDs by email.
    pub fn get_customers_by_email(self: &Arc<Self>) -> GetCustomersByEmailOperation {
        GetCustomersByEmailOperation(self.clone())
    }
    /// Read the selected campaign.
    pub fn get_campaign(self: &Arc<Self>) -> GetCampaignOperation {
        GetCampaignOperation(self.clone())
    }
    /// List workspace campaigns.
    pub fn list_campaigns(self: &Arc<Self>) -> ListCampaignsOperation {
        ListCampaignsOperation(self.clone())
    }
    /// Read campaign metrics for a UTC window.
    pub fn get_campaign_metrics(self: &Arc<Self>) -> GetCampaignMetricsOperation {
        GetCampaignMetricsOperation(self.clone())
    }
    fn send(&self, call: &Call<'_>, path: &str) -> Result<ProviderHttpResponse, FailureKind> {
        let key = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        if !providerhttp::is_header_safe_credential(key.reveal()) {
            return Err(FailureKind::Authentication);
        }
        let request = ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {}", key.reveal()));
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}
