// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Azure DevOps projects and work items in Dex Flows.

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

/// Per-request timeout and maximum body size used by the Azure DevOps queries.
pub struct Config {
    /// Azure DevOps API base URL including the organization name. Required.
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
/// A validated Azure DevOps API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call personal access tokens.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("azure-devops", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Azure DevOps connection is missing")?;
        if entry.provider != "azure-devops" {
            return Err("Azure DevOps project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Azure DevOps base URL")?
                        .to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Azure DevOps timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Azure DevOps response size setting")?
                }
                _ => return Err("unknown Azure DevOps setting".into()),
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
                        .get("personal_access_token")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Azure DevOps personal access token")?,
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
    /// Supply the transport used for Azure DevOps requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Azure DevOps response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Read one Azure DevOps work item.
    pub fn get_work_item(self: &Arc<Self>) -> GetWorkItemOperation {
        GetWorkItemOperation(self.clone())
    }
    /// List a page of Azure DevOps projects.
    pub fn list_projects(self: &Arc<Self>) -> ListProjectsOperation {
        ListProjectsOperation(self.clone())
    }
    /// Query work item IDs using WIQL.
    pub fn query_work_items(self: &Arc<Self>) -> QueryWorkItemsOperation {
        QueryWorkItemsOperation(self.clone())
    }
    fn resolve_token(&self, call: &Call<'_>) -> Result<SecretString, &'static str> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| "connection credentials are unavailable or invalid")?;
        let value = account.reveal();
        if !providerhttp::is_header_safe_credential(value) {
            return Err("connection credentials are unavailable or invalid");
        }
        Ok(account)
    }
    fn send(
        &self,
        token: &SecretString,
        path: &str,
        body: Option<Vec<u8>>,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let auth = basic_password(token.reveal());
        let mut request = providerhttp::ProviderHttpRequest::new(
            if body.is_some() { "POST" } else { "GET" },
            format!("{}{path}", self.endpoint),
        )
        .header("Accept", "application/json")
        .header("User-Agent", "Dex Connector (https://superdurable.io)")
        .header("Authorization", format!("Basic {auth}"));
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}

fn basic_password(token: &str) -> String {
    use base64::{Engine, engine::general_purpose::STANDARD};
    STANDARD.encode(format!(":{token}"))
}
