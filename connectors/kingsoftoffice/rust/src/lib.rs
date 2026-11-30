// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! WPS folder queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private application credentials resolved for each provider read.
#[derive(Clone)]
pub struct Credentials {
    /// Application ID from the WPS developer console.
    pub app_id: String,
    /// Private application key.
    pub app_key: SecretString,
}

/// Per-request timeout and maximum body size used by the Wps queries.
pub struct Config {
    /// Maximum entries in a page, from 1 through 500. Zero selects 100.
    pub page_size: usize,
    /// Sign folder requests when enabled for the application.
    pub request_signing_enabled: bool,
    /// API base URL. An empty value selects the WPS production endpoint.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            page_size: 100,
            request_signing_enabled: false,
            base_url: "https://openapi.wps.cn".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Wps API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    page_size: usize,
    signing: bool,
    token: std::sync::Mutex<Option<operations::ApplicationToken>>,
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
        let key = sdk::projectconfig::ConnectionKey::new("kingsoftoffice", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Wps connection is missing")?;
        if entry.provider != "kingsoftoffice" {
            return Err("Wps project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" | "pageSize" if value.as_str() == Some("") => {}
                "pageSize" => {
                    config.page_size =
                        usize::try_from(value.as_u64().ok_or("invalid WPS page size")?)?
                }
                "requestSigningEnabled" => {
                    config.request_signing_enabled =
                        value.as_bool().ok_or("invalid WPS signing setting")?
                }
                "baseUrl" => config.base_url = value.as_str().ok_or("invalid Wps origin")?.into(),
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Wps timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Wps response size setting")?
                }
                _ => return Err("unknown Wps setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Wps credential fields".into());
                }
                Ok(Credentials {
                    app_id: fields
                        .get("app_id")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing WPS application ID")?
                        .into(),
                    app_key: SecretString::new(
                        fields
                            .get("app_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Wps access token")?,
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
        Self::with_http_client(
            &origin,
            config.max_response_bytes,
            config.page_size,
            config.request_signing_enabled,
            credentials,
            http,
        )
    }
    /// Bind a transport, a validated API base URL, and a positive response size limit in bytes.
    pub fn with_http_client(
        origin: &str,
        max_response_bytes: usize,
        page_size: usize,
        signing: bool,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(origin)?;
        let page_size = if page_size == 0 { 100 } else { page_size };
        if page_size > 500 {
            return Err(ValidationError::new("WPS page size exceeds 500"));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new("Wps response limit must be positive"));
        }
        Ok(Self {
            page_size,
            signing,
            token: std::sync::Mutex::new(None),
            base_url: origin.trim_end_matches('/').into(),
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read one folder page with the selected application's credentials.
    pub fn list_folder_files(self: &Arc<Self>) -> ListFolderFilesOperation {
        ListFolderFilesOperation(self.clone())
    }
}
