// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Import Mixpanel events and read events, profile identities, and saved cohorts through Dex Steps.
#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod wire;
pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private HTTP Basic credentials resolved for the current Dex call.
#[derive(Clone)]
pub struct Credentials {
    /// Mixpanel service-account username.
    pub service_account_username: SecretString,
    /// Mixpanel service-account secret.
    pub service_account_secret: SecretString,
}
/// Ordinary project settings. Use the default configuration with a positive project ID.
pub struct Config {
    /// Positive Mixpanel project ID.
    pub project_id: i64,
    /// Ingestion URL. An empty string selects the US endpoint.
    pub base_url: String,
    /// Raw export URL. An empty string selects the US endpoint.
    pub export_base_url: String,
    /// Query API URL. An empty string selects the US endpoint.
    pub query_base_url: String,
    /// Per-request timeout. Zero selects fifteen seconds.
    pub timeout: Duration,
    /// Maximum response body size in bytes. Zero selects 2 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            project_id: 0,
            base_url: "https://api.mixpanel.com".into(),
            export_base_url: "https://data.mixpanel.com/api/2.0".into(),
            query_base_url: "https://mixpanel.com/api/query".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2097152,
        }
    }
}
impl Config {
    fn validate(mut self) -> Result<Self, ValidationError> {
        let defaults = Self::default();
        if self.project_id <= 0 {
            return Err(ValidationError::new("Mixpanel project ID must be positive"));
        }
        for (setting, fallback) in [
            (&mut self.base_url, defaults.base_url),
            (&mut self.export_base_url, defaults.export_base_url),
            (&mut self.query_base_url, defaults.query_base_url),
        ] {
            *setting = providerhttp::validate_base_url(if setting.is_empty() {
                &fallback
            } else {
                setting
            })?;
        }
        if self.timeout.is_zero() {
            self.timeout = defaults.timeout;
        }
        if self.max_response_bytes == 0 {
            self.max_response_bytes = defaults.max_response_bytes;
        }
        Ok(self)
    }
}
/// A project-scoped API client with reusable HTTP connections and per-call credentials.
pub struct Client {
    config: Config,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    public_http: ProviderHttpClient,
    local_http: ProviderHttpClient,
}
impl Client {
    /// Validate settings and use the SDK transport for public HTTPS and explicit loopback HTTP URLs.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let config = config.validate()?;
        let public_http = ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?;
        let local_http =
            ProviderHttpClient::new(config.timeout, AddressPolicy::PrivateNetworkHttp)?;
        Ok(Self {
            config,
            credentials,
            public_http,
            local_http,
        })
    }
    /// Bind a custom HTTP client for both public and loopback requests.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            config: config.validate()?,
            credentials,
            public_http: http.clone(),
            local_http: http,
        })
    }
    /// Load the named Mixpanel connection and resolve its current credentials on each dispatch.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("mixpanel", name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("missing Mixpanel connection")?;
        if entry.provider != "mixpanel" {
            return Err("unexpected Mixpanel provider".into());
        }
        let mut config = Config::default();
        for (field, value) in entry.configuration.to_json_object()? {
            match field.as_str() {
                "baseUrl" | "exportBaseUrl" | "queryBaseUrl" | "maxResponseBytes" | "timeout"
                    if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid ingestion URL")?.into()
                }
                "exportBaseUrl" => {
                    config.export_base_url = value.as_str().ok_or("invalid export URL")?.into()
                }
                "queryBaseUrl" => {
                    config.query_base_url = value.as_str().ok_or("invalid query URL")?.into()
                }
                "projectId" => config.project_id = value.as_i64().ok_or("invalid project ID")?,
                "timeout" => {
                    config.timeout = Duration::from_nanos(value.as_u64().ok_or("invalid timeout")?)
                }
                "maxResponseBytes" => {
                    config.max_response_bytes =
                        value.as_u64().ok_or("invalid response limit")?.try_into()?
                }
                _ => return Err("unknown Mixpanel configuration field".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("invalid Mixpanel credential fields".into());
                }
                Ok(Credentials {
                    service_account_username: SecretString::new(
                        fields
                            .get("service_account_username")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing username")?,
                    ),
                    service_account_secret: SecretString::new(
                        fields
                            .get("service_account_secret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing secret")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }
    /// Bind TrackEvent to this project.
    pub fn track_event(self: &Arc<Self>) -> TrackEventOperation {
        TrackEventOperation(self.clone())
    }
    /// Bind ExportEvents to this project.
    pub fn export_events(self: &Arc<Self>) -> ExportEventsOperation {
        ExportEventsOperation(self.clone())
    }
    /// Bind QueryProfiles to this project.
    pub fn query_profiles(self: &Arc<Self>) -> QueryProfilesOperation {
        QueryProfilesOperation(self.clone())
    }
    /// Bind ListSavedCohorts to this project.
    pub fn list_saved_cohorts(self: &Arc<Self>) -> ListSavedCohortsOperation {
        ListSavedCohortsOperation(self.clone())
    }
}
