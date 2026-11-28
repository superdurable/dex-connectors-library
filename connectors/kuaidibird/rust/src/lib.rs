// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! KuaidiBird waybill tracking queries for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;
mod response;
mod signed_request;
pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Account credentials resolved before each tracking request.
#[derive(Clone)]
pub struct Credentials {
    /// KuaidiBird merchant ID (EBusinessID), a decimal identifier from https://www.kdniao.com > user management console > 我的服务 (My Services) > 用户信息 (User Information).
    pub business_id: SecretString,
    /// Secret AppKey/API key paired with the merchant ID from https://www.kdniao.com > user management console > 我的服务 (My Services) > 用户信息 (User Information).
    pub api_key: SecretString,
}
/// Endpoint, per-request timeout and maximum body size used by the KuaidiBird queries.
pub struct Config {
    /// KuaidiBird API gateway URL. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 10 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.kdniao.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated KuaidiBird API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("kuaidibird", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("KuaidiBird connection is missing")?;
        if entry.provider != "kuaidibird" {
            return Err("KuaidiBird project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid KuaidiBird API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid KuaidiBird timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid KuaidiBird response size setting")?
                }
                _ => return Err("unknown KuaidiBird setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid credential fields".into());
                }
                let secret = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or("Missing credential")
                };
                Ok(Credentials {
                    business_id: secret("business_id")?,
                    api_key: secret("api_key")?,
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
    /// Supply the transport used for KuaidiBird requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "KuaidiBird response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Bind the authorized waybill trace query.
    pub fn query_tracking(self: &Arc<Self>) -> QueryTrackingOperation {
        QueryTrackingOperation(self.clone())
    }
    fn account(&self, call: &Call<'_>) -> Result<Credentials, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        if valid_credential(account.api_key.reveal())
            && (1..=20).contains(&account.business_id.reveal().len())
            && account
                .business_id
                .reveal()
                .bytes()
                .all(|c| c.is_ascii_digit())
        {
            Ok(account)
        } else {
            Err(FailureKind::Authentication)
        }
    }
    fn send(
        &self,
        account: &Credentials,
        input: &QueryTrackingInput,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        self.http
            .send_traced(&signed_request::build(&self.endpoint, account, input))
            .map_err(|_| FailureKind::Availability)
    }
}
fn valid_credential(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 512
        && value.trim() == value
        && !value.contains([' ', '\r', '\n', '\t'])
}
