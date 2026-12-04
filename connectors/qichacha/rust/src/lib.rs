// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Qichacha registration details queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use md5::{Digest, Md5};
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{
    sync::Arc,
    time::{Duration, SystemTime, UNIX_EPOCH},
};

/// Signing credentials for the Qichacha API. These values are resolved for each lookup.
#[derive(Clone)]
pub struct Credentials {
    /// Private application key assigned to the API consumer.
    pub app_key: SecretString,
    /// Signing secret paired with the application key.
    pub secret_key: SecretString,
}

/// Per-request timeout and maximum body size used by the Qichacha queries.
pub struct Config {
    /// Provider origin. An empty value selects the public API.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 262144 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.qichacha.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 262144,
        }
    }
}
/// A validated Qichacha API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("qichacha", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Qichacha connection is missing")?;
        if entry.provider != "qichacha" {
            return Err("Qichacha project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Qichacha API origin")?.into();
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Qichacha timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Qichacha response size setting")?
                }
                _ => return Err("unknown Qichacha setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Qichacha credential fields".into());
                }
                let key = |name| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or("Missing Qichacha credential field")
                };
                Ok(Credentials {
                    app_key: key("app_key")?,
                    secret_key: key("secret_key")?,
                })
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
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        let origin = providerhttp::validate_base_url(&config.base_url)?;
        let policy = if origin.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &origin,
            config.max_response_bytes,
            credentials,
            http,
            Arc::new(SystemTime::now),
        )
    }
    /// Bind a transport and signing clock. The response limit is positive and measured in bytes.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Qichacha requires a positive response limit",
            ));
        }
        Ok(Self {
            endpoint: providerhttp::validate_base_url(base_url)?,
            max_response_bytes,
            credentials,
            http,
            clock,
        })
    }
    /// Read mainland enterprise registration details.
    pub fn get_enterprise_basic_details(self: &Arc<Self>) -> GetEnterpriseBasicDetailsOperation {
        GetEnterpriseBasicDetailsOperation(self.clone())
    }
    fn signing_credentials(&self, call: &Call<'_>) -> Result<Credentials, FailureKind> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        for key in [&keys.app_key, &keys.secret_key] {
            let value = key.reveal();
            if value.is_empty()
                || value.len() > 512
                || !value.bytes().all(|b| (33..=126).contains(&b))
            {
                return Err(FailureKind::Authentication);
            }
        }
        Ok(keys)
    }

    fn lookup(
        &self,
        keyword: &str,
        keys: &Credentials,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let timestamp = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(d) => i128::from(d.as_secs()),
            Err(e) => {
                -i128::from(e.duration().as_secs()) - i128::from(e.duration().subsec_nanos() != 0)
            }
        }
        .to_string();
        let signature = Md5::new()
            .chain_update(keys.app_key.reveal().as_bytes())
            .chain_update(timestamp.as_bytes())
            .chain_update(keys.secret_key.reveal().as_bytes())
            .finalize();
        let query = providerhttp::encode_query_values(&std::collections::BTreeMap::from([
            ("key".into(), vec![keys.app_key.reveal().to_owned()]),
            ("keyword".into(), vec![keyword.to_owned()]),
        ]));
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}/ECIV4/GetBasicDetailsByName?{query}", self.endpoint),
        )
        .header("Accept", "application/json")
        .header("Timespan", timestamp)
        .header("Token", hex::encode_upper(signature));
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Availability)
    }
}
