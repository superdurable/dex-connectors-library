// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Deel contract queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse, ProviderHttpTransport,
};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private organization credentials resolved for each provider read.
#[derive(Clone)]
pub struct Credentials {
    /// Organization token with contracts:read permission.
    pub api_token: SecretString,
}

/// Per-request timeout and maximum body size used by the Deel queries.
pub struct Config {
    /// API base URL. An empty value selects the Sandbox endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api-staging.letsdeel.com/rest".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Deel API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("deel", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Deel connection is missing")?;
        if entry.provider != "deel" {
            return Err("Deel project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => config.base_url = value.as_str().ok_or("invalid Deel origin")?.into(),
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Deel timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Deel response size setting")?
                }
                _ => return Err("unknown Deel setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Deel credential fields".into());
                }
                Ok(Credentials {
                    api_token: SecretString::new(
                        fields
                            .get("api_token")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Deel access token")?,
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
        let origin = if config.base_url.is_empty() {
            defaults.base_url
        } else {
            config.base_url
        };
        let policy = if origin.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, policy)?,
        };
        Self::with_http_client(&origin, config.max_response_bytes, credentials, http)
    }
    /// Bind a transport, a validated API base URL, and a positive response size limit in bytes.
    pub fn with_http_client(
        origin: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(origin)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new("Deel response limit must be positive"));
        }
        Ok(Self {
            base_url: origin.trim_end_matches('/').into(),
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read the ID, type, and status of one contract.
    pub fn get_contract(self: &Arc<Self>) -> GetContractOperation {
        GetContractOperation(self.clone())
    }
    /// Read one page of contract summaries.
    pub fn list_contracts(self: &Arc<Self>) -> ListContractsOperation {
        ListContractsOperation(self.clone())
    }
    /// Read task identities and statuses for one contract.
    pub fn list_contract_tasks(self: &Arc<Self>) -> ListContractTasksOperation {
        ListContractTasksOperation(self.clone())
    }
    /// Read one page of amendment workflow states.
    pub fn list_contract_amendments(self: &Arc<Self>) -> ListContractAmendmentsOperation {
        ListContractAmendmentsOperation(self.clone())
    }
    /// Read one page of termination reason labels.
    pub fn list_termination_reasons(self: &Arc<Self>) -> ListTerminationReasonsOperation {
        ListTerminationReasonsOperation(self.clone())
    }
    fn read(&self, call: &Call<'_>, path: &str) -> Result<ProviderHttpResponse, FailureKind> {
        let credentials = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let token = credentials.api_token.reveal();
        if token.is_empty() || !providerhttp::is_header_safe_credential(token) {
            return Err(FailureKind::Authentication);
        }
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.base_url))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {token}"));
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}
