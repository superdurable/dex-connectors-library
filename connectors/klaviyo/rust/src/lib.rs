// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Klaviyo profile reads and deduplicated event writes for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod operations;
mod profiles;
mod provider_fields;
pub use operations::*;
pub use profiles::{
    CreateEventInput, EventAcceptance, GetProfileInput, ListProfilesInput, Profile, ProfilesPage,
};

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpRequest, ProviderHttpResponse,
};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// The private API key resolved for each attempt of the named connection.
pub type Credentials = SecretString;

/// Endpoint, per-request timeout and maximum body size used by profile and event operations.
pub struct Config {
    /// Klaviyo API root including /api. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://a.klaviyo.com/api".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2 << 20,
        }
    }
}
/// A validated Klaviyo API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("klaviyo", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Klaviyo connection is missing")?;
        if entry.provider != "klaviyo" {
            return Err("Klaviyo project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Klaviyo API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Klaviyo timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Klaviyo response size setting")?
                }
                _ => return Err("unknown Klaviyo setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Klaviyo credential fields".into());
                }
                fields
                    .get("private_api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Klaviyo private API key".into())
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
    /// Supply the transport used for Klaviyo requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Klaviyo response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Bind a single-profile lookup.
    pub fn get_profile(self: &Arc<Self>) -> GetProfileOperation {
        GetProfileOperation(self.clone())
    }

    /// Bind a paginated profile query.
    pub fn list_profiles(self: &Arc<Self>) -> ListProfilesOperation {
        ListProfilesOperation(self.clone())
    }

    /// Bind a deduplicated event submission.
    pub fn create_event(self: &Arc<Self>) -> CreateEventOperation {
        CreateEventOperation(self.clone())
    }

    fn send(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Vec<u8>,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let key = self.credentials.resolve(call).map_err(|error| {
            let terminal = sdk::is_reauthorization_required(&*error)
                || error
                    .downcast_ref::<sdk::projectconfig::ProjectConfigError>()
                    .is_some_and(|e| !e.is_retryable());
            if terminal {
                FailureKind::Authentication
            } else {
                FailureKind::Availability
            }
        })?;
        if !providerhttp::is_header_safe_credential(key.reveal()) {
            return Err(FailureKind::Authentication);
        }
        let request = ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
            .header("Authorization", format!("Klaviyo-API-Key {}", key.reveal()))
            .header("Content-Type", "application/vnd.api+json")
            .header("Accept", "application/vnd.api+json")
            .header("Revision", "2026-10-15")
            .body(body);
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}
