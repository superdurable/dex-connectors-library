// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Cainiao waybill tracking queries for Dex Flows.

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

/// Credentials resolved at each waybill query.
#[derive(Clone)]
pub struct Credentials {
    /// TOP application AppKey from https://developer.alibaba.com under 控制台 > 开发 > 我的应用 > 应用管理.
    pub app_key: String,
    /// Secret paired with AppKey at https://developer.alibaba.com under 控制台 > 开发 > 我的应用 > 应用管理 > 应用信息.
    pub app_secret: SecretString,
    /// Authorized merchant SessionKey (access token) from https://developer.alibaba.com under 控制台 > 开发 > 我的应用 > 授权工具 after the merchant authorizes this application for the electronic-waybill API.
    pub session_key: SecretString,
}
/// Endpoint, per-request timeout and maximum body size used by the Cainiao queries.
pub struct Config {
    /// Cainiao API gateway URL. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 64 KiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://eco.taobao.com/router/rest".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}
/// A validated Cainiao API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    clock: Arc<dyn Fn() -> std::time::SystemTime + Send + Sync>,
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
        let key = sdk::projectconfig::ConnectionKey::new("cainiao", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Cainiao connection is missing")?;
        if entry.provider != "cainiao" {
            return Err("Cainiao project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Cainiao API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Cainiao timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Cainiao response size setting")?
                }
                _ => return Err("unknown Cainiao setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid credential fields".into());
                }
                let text = |key: &str| {
                    fields
                        .get(key)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing credential field")
                };
                Ok(Credentials {
                    app_key: text("appKey")?.into(),
                    app_secret: SecretString::new(text("appSecret")?),
                    session_key: SecretString::new(text("sessionKey")?),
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
    /// Supply the transport used for Cainiao requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        Self::with_clock(
            base_url,
            max_response_bytes,
            credentials,
            http,
            Arc::new(std::time::SystemTime::now),
        )
    }
    /// Supply the clock used to sign a request.
    pub fn with_clock(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        clock: Arc<dyn Fn() -> std::time::SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        let parsed =
            url::Url::parse(&endpoint).map_err(|_| ValidationError::new("Invalid gateway URL"))?;
        if parsed.query().is_some()
            || parsed.fragment().is_some()
            || !matches!(parsed.path(), "/" | "/router/rest")
        {
            return Err(ValidationError::new("Invalid gateway path"));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Cainiao response limit must be positive",
            ));
        }
        Ok(Self {
            clock,
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// Bind the authorized waybill trace query.
    pub fn query_waybill_trace(self: &Arc<Self>) -> QueryWaybillTraceOperation {
        QueryWaybillTraceOperation(self.clone())
    }
    fn send(
        &self,
        call: &Call<'_>,
        input: &QueryWaybillTraceInput,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let account = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        if !(printable(&account.app_key, 4096)
            && printable(account.app_secret.reveal(), 4096)
            && printable(account.session_key.reveal(), 4096))
        {
            return Err(FailureKind::Authentication);
        }
        let request = signed_request::build(&self.endpoint, &account, input, (self.clock)());
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
}
fn printable(s: &str, limit: usize) -> bool {
    !s.is_empty() && s.len() <= limit && s.bytes().all(|b| (33..=126).contains(&b))
}
