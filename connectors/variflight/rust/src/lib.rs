// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! VariFlight flight status queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use md5::{Digest, Md5};
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse, ProviderHttpTransport,
};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Signing credentials for the VariFlight API. These values are resolved for each lookup.
#[derive(Clone)]
pub struct Credentials {
    /// Private application key assigned to the API consumer.
    pub app_id: SecretString,
    /// Signing secret paired with the application key.
    pub app_security: SecretString,
}

/// Per-request timeout and maximum body size used by the VariFlight queries.
pub struct Config {
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated VariFlight API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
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
        let key = sdk::projectconfig::ConnectionKey::new("variflight", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("VariFlight connection is missing")?;
        if entry.provider != "variflight" {
            return Err("VariFlight project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid VariFlight timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid VariFlight response size setting")?
                }
                _ => return Err("unknown VariFlight setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid VariFlight credential fields".into());
                }
                let key = |name| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or("Missing VariFlight credential field")
                };
                Ok(Credentials {
                    app_id: key("appID")?,
                    app_security: key("appSecurity")?,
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
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?,
        };
        Self::with_http_client(config.max_response_bytes, credentials, http)
    }
    /// Bind a custom transport. The response limit is one through 16 MiB, measured in bytes.
    pub fn with_http_client(
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        if !(1..=(16 << 20)).contains(&max_response_bytes) {
            return Err(ValidationError::new("Invalid VariFlight response limit"));
        }
        Ok(Self {
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read flight status for a local departure date.
    pub fn get_flight_status(self: &Arc<Self>) -> GetFlightStatusOperation {
        GetFlightStatusOperation(self.clone())
    }
    fn signing_credentials(&self, call: &Call<'_>) -> Result<Credentials, FailureKind> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        for key in [&keys.app_id, &keys.app_security] {
            let value = key.reveal();
            if value.is_empty()
                || value.len() > 1024
                || value.trim() != value
                || value.bytes().any(|b| b < 32 || b == 127)
            {
                return Err(FailureKind::Authentication);
            }
        }
        Ok(keys)
    }

    fn lookup(
        &self,
        input: &GetFlightStatusInput,
        keys: &Credentials,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let app = keys.app_id.reveal();
        let canonical = format!(
            "appid={app}&date={}&fnum={}&lang=EN",
            input.departure_date, input.flight_number
        );
        let first = Md5::new()
            .chain_update(canonical.as_bytes())
            .chain_update(keys.app_security.reveal().as_bytes())
            .finalize();
        let token = hex::encode(Md5::digest(hex::encode(first)));
        let query = providerhttp::encode_query_values(&std::collections::BTreeMap::from([
            ("appid".into(), vec![app.to_owned()]),
            ("date".into(), vec![input.departure_date.clone()]),
            ("fnum".into(), vec![input.flight_number.clone()]),
            ("lang".into(), vec!["EN".into()]),
            ("token".into(), vec![token]),
        ]));
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("https://open-al.variflight.com/api/flight?{query}"),
        )
        .header("Accept", "application/json");
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
