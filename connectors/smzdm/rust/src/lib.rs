// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the SMZDM product catalog from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::BalanceFields as WireFields;

use std::collections::BTreeMap;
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

/// Select products by keyword.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchProductsInput {
    /// keyword is the product search term, limited to 100 Unicode characters.
    pub keyword: String,
}
/// A page of matching products.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProductPage {
    /// total is the provider-reported matching entry count.
    pub total: i64,
    /// products contains at most 20 items from the first page.
    pub products: Vec<Product>,
}
/// Public product metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Product {
    /// title is the indexed product title.
    pub title: String,
    /// priceYuan is the provider-reported product price in Chinese yuan.
    pub price_yuan: f64,
}
/// Settings for a single provider request.
pub struct Config {
    /// Source label registered with SMZDM. Blank selects dex.
    pub request_from: String,
    /// Provider base URL. Blank uses the manifest default.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            request_from: "dex".into(),
            base_url: "https://openapi.smzdm.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Application key for signed requests.
    pub app_key: SecretString,
    /// Signing secret retained outside the Flow.
    pub app_secret: SecretString,
}
/// Bound product query. Construct once and share the HTTP client across calls.
pub struct SearchProductsOperation {
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    request_from: String,

    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl SearchProductsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("smzdm", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("SMZDM connection is missing")?;
        if entry.provider != "smzdm" {
            return Err("SMZDM project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "requestFrom" => {
                    config.request_from =
                        value.as_str().ok_or("invalid SMZDM request source")?.into();
                }
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid SMZDM API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid SMZDM timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid SMZDM response size setting")?
                }
                _ => return Err("unknown SMZDM setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Unexpected credential fields".into());
                }
                let secret_field = |name| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or_else(|| String::from("Invalid credential field"))
                };
                Ok(Credentials {
                    app_key: secret_field("app_key")?,
                    app_secret: secret_field("app_secret")?,
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let mut config = config;
        if config.base_url.is_empty() {
            config.base_url = "https://openapi.smzdm.com".into();
        }
        let defaults = Config::default();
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
        Self::with_signing_clock(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
            &config.request_from,
            Arc::new(SystemTime::now),
        )
    }

    /// Bind the deployment origin, a caller-supplied transport and a positive byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        Self::with_signing_clock(
            credentials,
            http,
            max_response_bytes,
            base_url,
            "dex",
            Arc::new(SystemTime::now),
        )
    }

    /// Bind the provider transport and clock used to sign each request.
    pub fn with_signing_clock(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        request_from: &str,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        let request_from = if request_from.is_empty() {
            "dex"
        } else {
            request_from
        };
        if !valid_text(request_from) || request_from.len() > 128 {
            return Err(ValidationError::new("Invalid SMZDM request source"));
        }
        let origin = sdk::providerhttp::validate_base_url(base_url)?;
        let endpoint = origin;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "SMZDM response size limit must be positive",
            ));
        }
        Ok(Self {
            clock,
            request_from: request_from.into(),
            credentials,
            endpoint,
            http,
            max_response_bytes,
        })
    }
}

impl Query for SearchProductsOperation {
    type Input = SearchProductsInput;
    type Output = ProductPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchProducts::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_text(&input.keyword) || input.keyword.chars().count() > 100 {
            return rejected("defect", FailureKind::Validation, "Invalid search input");
        }
        let keys = match self.credentials.resolve(call) {
            Ok(keys) if valid_key(keys.app_key.reveal()) && valid_key(keys.app_secret.reveal()) => {
                keys
            }
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid signing credentials",
                );
            }
        };
        let request = self.build_request(&input.keyword, &keys);
        self.read_response(&request, &keys)
    }
}
impl SearchProductsOperation {
    fn build_request(&self, keyword: &str, keys: &Credentials) -> ProviderHttpRequest {
        let timestamp = match (self.clock)().duration_since(SystemTime::UNIX_EPOCH) {
            Ok(elapsed) => i128::from(elapsed.as_secs()),
            Err(before) => {
                -i128::from(before.duration().as_secs())
                    - i128::from(before.duration().subsec_nanos() != 0)
            }
        };
        let mut parameters = BTreeMap::from([
            ("app_key", keys.app_key.reveal().to_owned()),
            ("c", "new_wiki".into()),
            ("offset", "0".into()),
            ("request_from", self.request_from.clone()),
            ("s", keyword.into()),
            ("size", "20".into()),
            ("timestamp", timestamp.to_string()),
        ]);
        let secret = keys.app_secret.reveal();
        let mut signed = secret.to_owned();
        for (name, value) in &parameters {
            signed.push_str(name);
            signed.push_str(value);
        }
        signed.push_str(secret);
        parameters.insert("sign", format!("{:X}", md5::compute(signed)));
        let query = parameters
            .into_iter()
            .map(|(name, value)| (name.to_owned(), vec![value]))
            .collect();
        ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/v1/searchapi/search/list?{}",
                self.endpoint,
                sdk::providerhttp::encode_query_values(&query)
            ),
        )
        .header("Accept", "application/json")
    }

    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        keys: &Credentials,
    ) -> QueryAttempt<ProductPage> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "SMZDM request failed", 0.0),
        };
        let status = response.status();

        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if matches!(status, 408 | 429 | 500..) {
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "SMZDM temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "SMZDM response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Availability, "SMZDM response interrupted", 0.0);
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    400 | 404 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
                "SMZDM rejected the request",
            );
        }
        decode_page(&body, keys).unwrap_or_else(invalid)
    }
}
/// Bind the product operation to its branch targets and validate the Step configuration.
pub fn new_search_products_step<Input>(
    config: QueryStepConfig<Input, SearchProductsOperation>,
) -> Result<QueryStep<Input, SearchProductsOperation>, ValidationError> {
    if config.connection.provider != r"smzdm" {
        return Err(ValidationError::new("SMZDM connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 2048 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ProductPage> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid SMZDM response",
    )
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct Items {
    total: Option<i64>,
    rows: Option<Vec<Option<Row>>>,
}
impl TryFrom<WireFields> for Items {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            total: fields.optional("total_num")?,
            rows: fields.optional("rows")?,
        })
    }
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct Row {
    title: Option<String>,
    price: Option<f64>,
}
impl TryFrom<WireFields> for Row {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            title: fields.optional("title")?,
            price: fields.optional("pro_price")?,
        })
    }
}
fn decode_page(body: &[u8], keys: &Credentials) -> Option<QueryAttempt<ProductPage>> {
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    let status = envelope.optional::<bool>("status").ok()??;
    let items = envelope.optional::<Items>("data").ok()?;
    if !status {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "SMZDM rejected the search",
        ));
    }
    let items = items?;
    let total = items.total?;
    let rows = items.rows?;
    if total < 0 || rows.len() > 20 {
        return None;
    }
    let mut products = Vec::with_capacity(rows.len());
    for row in rows {
        let row = row?;
        products.push(Product {
            title: row.title.filter(|v| !v.is_empty())?,
            price_yuan: row.price.filter(|v| *v >= 0.0)?,
        });
    }
    if products.iter().any(|product| {
        product.title.contains(keys.app_key.reveal())
            || product.title.contains(keys.app_secret.reveal())
    }) {
        return Some(rejected(
            "defect",
            FailureKind::Authentication,
            "SMZDM product contained a credential",
        ));
    }
    Some(QueryAttempt::branch(
        "listed",
        ProductPage { total, products },
        Receipt::default(),
        None,
    ))
}
fn valid_text(value: &str) -> bool {
    !value.is_empty() && value == value.trim() && !value.chars().any(char::is_control)
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ProductPage> {
    QueryAttempt::branch(
        branch,
        ProductPage::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"smzdm", "searchProducts", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ProductPage> {
    QueryAttempt::retry(
        Failure::new(kind, r"smzdm", "searchProducts", message),
        delay,
    )
}
