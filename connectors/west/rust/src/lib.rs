// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the West.cn domain catalog from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::BalanceFields as WireFields;

use md5::{Digest, Md5};
use std::sync::Arc;
use std::time::{Duration, SystemTime};

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, parse_retry_after,
    read_bounded_body,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, SecretString, ValidationError,
};
use serde::{Deserialize, Serialize};

/// Select one domain page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDomainsInput {
    /// One-based page number up to 1,000,000. Zero selects the first page.
    pub page: i64,
    /// Number of domains per page from 1 through 100. Zero selects 20.
    pub limit: i64,
}
/// Domain page returned to Dex.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ListDomainsOutput {
    /// Registered domains returned in provider order.
    pub domains: Vec<Domain>,
    /// Page number reported by West.cn.
    pub page: i64,
    /// Total pages reported by West.cn.
    pub total_pages: i64,
    /// Total domains reported by West.cn.
    pub total: i64,
}
/// Metadata for one domain visible to the connection.
#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Domain {
    /// Registered domain name.
    pub name: String,
    /// Expiration date text returned by West.cn.
    pub expires_at: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Reseller API origin without a path.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.west.cn".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Reseller account username.
    pub username: String,
    /// Reseller API password used to sign each request.
    pub api_password: SecretString,
}
/// Bound domain query. Construct once and share the HTTP client across calls.
pub struct ListDomainsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    max_response_bytes: usize,
}

impl ListDomainsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("west", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("West.cn connection is missing")?;
        if entry.provider != "west" {
            return Err("West.cn project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid West.cn API URL setting")?
                        .into()
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid West.cn timeout")?;
                    if nanos > 0 {
                        config.timeout = Duration::from_nanos(nanos as u64);
                    }
                }
                "maxResponseBytes" => {
                    let bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid West.cn response size")?;
                    if bytes > 0 {
                        config.max_response_bytes = bytes;
                    }
                }
                _ => return Err("unknown West.cn setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                let text = |field| {
                    fields
                        .get(field)
                        .and_then(serde_json::Value::as_str)
                        .ok_or_else(|| "Invalid West.cn credentials".to_string())
                };
                if fields.len() != 2 {
                    return Err("Invalid West.cn credential fields".into());
                }
                Ok(Credentials {
                    username: text("username")?.into(),
                    api_password: SecretString::new(text("api_password")?),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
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
        Self::with_base_url(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
            Arc::new(SystemTime::now),
        )
    }

    /// Bind a reseller API origin, transport, positive byte limit, and clock used for request signing.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        let origin = sdk::providerhttp::validate_base_url(base_url)?;
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new(
                "West.cn requires a deployment origin without a path",
            ));
        }
        let endpoint = origin;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "West.cn response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            clock,
            endpoint,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListDomainsOperation {
    type Input = ListDomainsInput;
    type Output = ListDomainsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDomains::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(&token.username) && valid_key(token.api_password.reveal()) => {
                token
            }
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid West.cn API token",
                );
            }
        };
        let page = if input.page == 0 { 1 } else { input.page };
        let limit = if input.limit == 0 { 20 } else { input.limit };
        if !(1..=1000000).contains(&page) || !(1..=100).contains(&limit) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid West.cn domain page",
            );
        }
        let timestamp = match (self.clock)().duration_since(std::time::UNIX_EPOCH) {
            Ok(elapsed) => elapsed.as_millis().to_string(),
            Err(before) => format!("-{}", before.duration().as_nanos().div_ceil(1_000_000)),
        };
        let mut digest = Md5::new();
        digest.update(token.username.as_bytes());
        digest.update(token.api_password.reveal().as_bytes());
        digest.update(timestamp.as_bytes());
        let signature = hex::encode(digest.finalize());
        let parameters = form_urlencoded::Serializer::new(String::new())
            .append_pair("act", "getdomains")
            .append_pair("limit", &limit.to_string())
            .append_pair("page", &page.to_string())
            .append_pair("time", &timestamp)
            .append_pair("token", &signature)
            .append_pair("username", &token.username)
            .finish();
        let request = ProviderHttpRequest::new(
            "GET",
            format!("{}/api/v2/domain/?{parameters}", self.endpoint),
        )
        .header("Accept", "application/json");
        let body = match self.send(&request) {
            Ok(bytes) => bytes,
            Err(attempt) => return *attempt,
        };
        read_domains(&body, limit).unwrap_or_else(invalid)
    }
}
impl ListDomainsOperation {
    fn send(
        &self,
        request: &ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListDomainsOutput>>> {
        let mut response = self.http.send_traced(request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "West.cn request failed",
                0.0,
            ))
        })?;
        let status = response.status();
        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            let kind = if status == 429 {
                FailureKind::RateLimit
            } else {
                FailureKind::Availability
            };
            return Err(Box::new(retry(
                kind,
                "West.cn temporarily unavailable",
                delay,
            )));
        }
        let body = read_bounded_body(&mut response, self.max_response_bytes).map_err(|error| {
            Box::new(match error {
                ProviderHttpError::BodyTooLarge(_) => rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "West.cn response exceeded the configured limit",
                ),
                _ => retry(
                    FailureKind::Availability,
                    "West.cn response was interrupted",
                    0.0,
                ),
            })
        })?;
        if status != 200 {
            return Err(Box::new(rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "West.cn rejected the request",
            )));
        }
        Ok(body)
    }
}
/// Bind the domain query to its branch targets and validate the Step configuration.
pub fn new_list_domains_step<Input>(
    config: QueryStepConfig<Input, ListDomainsOperation>,
) -> Result<QueryStep<Input, ListDomainsOperation>, ValidationError> {
    if config.connection.provider != r"west" {
        return Err(ValidationError::new(
            "West.cn connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty()
        && key.len() <= 512
        && key.trim() == key
        && !key.chars().any(|c| c <= ' ' || c == '\u{7f}')
}
fn invalid() -> QueryAttempt<ListDomainsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid West.cn response",
    )
}
fn decode_provider_text(body: &[u8]) -> String {
    // West's two-byte GBK permits a single-byte euro and excludes GB18030 extension characters.
    let mut encoded = Vec::with_capacity(body.len());
    let mut bytes = body.iter().copied().peekable();
    while let Some(lead) = bytes.next() {
        match lead {
            0..=127 => encoded.push(lead),
            128 => encoded.extend_from_slice(&[0xa2, 0xe3]),
            129..=254
                if bytes
                    .peek()
                    .is_some_and(|trail| matches!(trail, 0x40..=0x7e | 0x80..=0xfe)) =>
            {
                let trail = bytes.next().expect("validated GBK trail byte");
                encoded.extend(if (lead, trail) == (0xa3, 0xa0) {
                    [0xa1, 0xa1]
                } else {
                    [lead, trail]
                });
            }
            _ => encoded.push(0xff),
        }
    }
    let (decoded, _) = encoding_rs::GB18030.decode_without_bom_handling(&encoded);
    decoded
        .chars()
        .map(|c| match c {
            '\u{e000}'..='\u{f8ff}'
            | '\u{fe10}'..='\u{fe19}'
            | '\u{9fb4}'..='\u{9fbb}'
            | '\u{1e3f}' => '\u{fffd}',
            other => other,
        })
        .collect()
}
fn read_domains(body: &[u8], limit: i64) -> Option<QueryAttempt<ListDomainsOutput>> {
    let decoded = decode_provider_text(body);
    let envelope: WireFields = serde_json::from_str(&decoded).ok()?;
    let result = envelope.optional::<i64>("result").ok()??;
    let data = envelope.optional::<WireFields>("data").ok()?;
    let has_data = data.is_some();
    let data = data.unwrap_or_default();
    let items = data
        .optional::<Vec<Option<WireFields>>>("items")
        .ok()?
        .unwrap_or_default();
    let page = data.optional::<i64>("pageno").ok()?.unwrap_or_default();
    let total_pages = data.optional::<i64>("totalpages").ok()?.unwrap_or_default();
    let total = data.optional::<i64>("total").ok()?.unwrap_or_default();
    let mut domains = Vec::with_capacity(items.len());
    for item in items {
        let item = item.unwrap_or_default();
        domains.push(Domain {
            name: item.optional::<String>("domain").ok()?.unwrap_or_default(),
            expires_at: item.optional::<String>("expdate").ok()?.unwrap_or_default(),
        });
    }
    if result != 200 {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "West.cn rejected the domain-list request",
        ));
    }
    if !has_data
        || domains.len() > limit as usize
        || page < 0
        || total_pages < 0
        || total < 0
        || domains.iter().any(|d| {
            d.name.is_empty()
                || d.name.len() > 253
                || d.name.trim() != d.name
                || d.expires_at.is_empty()
                || d.expires_at.len() > 64
        })
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "listed",
        ListDomainsOutput {
            domains,
            page,
            total_pages,
            total,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListDomainsOutput> {
    QueryAttempt::branch(
        branch,
        ListDomainsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"west", "listDomains", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListDomainsOutput> {
    QueryAttempt::retry(Failure::new(kind, r"west", "listDomains", message), delay)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn decode_every_gbk_byte_pair_like_the_go_connector() {
        let mut corpus = vec![0x81, 0x30, 0x81, 0x30, 10];
        for first in 0..=255 {
            for second in 0..=255 {
                corpus.extend([first, second, 10]);
            }
        }
        let decoded = decode_provider_text(&corpus);
        assert_eq!(
            hex::encode(Md5::digest(decoded.as_bytes())),
            "77a9979336be5167c818294226ecfa5e"
        );
    }
}
