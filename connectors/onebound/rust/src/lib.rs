// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Onebound product catalog from a Dex Query Step.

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
    /// keyword is a nonempty public product search term, at most 100 runes.
    pub keyword: String,
    /// pageNumber is one-based; zero selects the first page.
    pub page_number: i64,
}
/// A page of matching products.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProductSearchPage {
    /// pageNumber is the provider's one-based page number.
    pub page_number: i64,
    /// total is the provider's total matching product count.
    pub total: i64,
    /// products contains at most 40 product listings.
    pub products: Vec<ProductSearchItem>,
}
/// Public product metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ProductSearchItem {
    /// productID is 1688's product identifier.
    #[serde(rename = "productID")]
    pub product_id: String,
    /// title is the public listing title.
    pub title: String,
    /// price is the provider's displayed price string.
    pub price: String,
    /// detailURL is the public 1688 product page.
    #[serde(rename = "detailURL")]
    pub detail_url: String,
}
/// Settings for a single provider request.
pub struct Config {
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
            base_url: "https://api-gw.onebound.cn".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Application key for signed requests.
    pub api_key: SecretString,
    /// Signing secret retained outside the Flow.
    pub api_secret: SecretString,
}
/// Bound product query. Construct once and share the HTTP client across calls.
pub struct SearchProductsOperation {
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,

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
        let key = sdk::projectconfig::ConnectionKey::new("onebound", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Onebound connection is missing")?;
        if entry.provider != "onebound" {
            return Err("Onebound project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Onebound API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Onebound timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Onebound response size setting")?
                }
                _ => return Err("unknown Onebound setting".into()),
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
                    api_key: secret_field("api_key")?,
                    api_secret: secret_field("api_secret")?,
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
            config.base_url = "https://api-gw.onebound.cn".into();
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
            Arc::new(SystemTime::now),
        )
    }

    /// Bind the provider transport and clock used to sign each request.
    pub fn with_signing_clock(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        let origin = sdk::providerhttp::validate_base_url(base_url)?;
        let endpoint = origin;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Onebound response size limit must be positive",
            ));
        }
        Ok(Self {
            clock,
            credentials,
            endpoint,
            http,
            max_response_bytes,
        })
    }
}

impl Query for SearchProductsOperation {
    type Input = SearchProductsInput;
    type Output = ProductSearchPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchProducts::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_text(&input.keyword)
            || input.keyword.chars().count() > 100
            || input.keyword.contains(['&', '=', '?', '#'])
            || !(0..=100000).contains(&input.page_number)
        {
            return rejected("defect", FailureKind::Validation, "Invalid search input");
        }
        let keys = match self.credentials.resolve(call) {
            Ok(keys) if valid_key(keys.api_key.reveal()) && valid_key(keys.api_secret.reveal()) => {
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
        let page = input.page_number.max(1);
        let request = self.build_request(&input.keyword, page, &keys);
        self.read_response(&request, page, &keys)
    }
}
impl SearchProductsOperation {
    fn build_request(&self, keyword: &str, page: i64, keys: &Credentials) -> ProviderHttpRequest {
        let now: chrono::DateTime<chrono::Utc> = (self.clock)().into();
        let zone = chrono::FixedOffset::east_opt(8 * 3600).expect("UTC+8");
        let mut parameters = BTreeMap::from([
            ("api_name", "item_search".to_owned()),
            ("key", keys.api_key.reveal().to_owned()),
            ("page", page.to_string()),
            ("page_size", "40".into()),
            ("q", keyword.into()),
            (
                "dateline",
                now.with_timezone(&zone)
                    .format("%Y-%m-%d %H:%M:%S")
                    .to_string(),
            ),
        ]);
        let secret = keys.api_secret.reveal();
        let suffix = if secret.len() == 32 {
            secret.to_owned()
        } else {
            format!("{:x}", md5::compute(secret))
        };
        let mut signed = parameters
            .iter()
            .filter(|(_, value)| !value.is_empty() && !value.starts_with('@'))
            .map(|(name, value)| format!("{name}={value}"))
            .collect::<Vec<_>>()
            .join("&");
        signed.push_str(&suffix);
        parameters.remove("api_name");
        parameters.insert("sign", format!("{:x}", md5::compute(signed)));
        let query = parameters
            .into_iter()
            .map(|(name, value)| (name.to_owned(), vec![value]))
            .collect();
        ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/1688/item_search/?{}",
                self.endpoint,
                sdk::providerhttp::encode_query_values(&query)
            ),
        )
        .header("Accept", "application/json")
    }

    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        page: i64,
        keys: &Credentials,
    ) -> QueryAttempt<ProductSearchPage> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Onebound request failed", 0.0),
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
                "Onebound temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Onebound response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Onebound response interrupted",
                    0.0,
                );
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
                "Onebound rejected the request",
            );
        }
        decode_page(&body, page, keys).unwrap_or_else(invalid)
    }
}
/// Bind the product operation to its branch targets and validate the Step configuration.
pub fn new_search_products_step<Input>(
    config: QueryStepConfig<Input, SearchProductsOperation>,
) -> Result<QueryStep<Input, SearchProductsOperation>, ValidationError> {
    if config.connection.provider != r"onebound" {
        return Err(ValidationError::new(
            "Onebound connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 2048 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ProductSearchPage> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Onebound response",
    )
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct Items {
    page: Option<String>,
    total: Option<i64>,
    rows: Option<Vec<Option<Row>>>,
}
impl TryFrom<WireFields> for Items {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            page: fields.optional("page")?,
            total: fields.optional("total_results")?,
            rows: fields.optional("item")?,
        })
    }
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct Row {
    id: Option<String>,
    title: Option<String>,
    price: Option<String>,
    url: Option<String>,
}
impl TryFrom<WireFields> for Row {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            id: fields.optional("num_iid")?,
            title: fields.optional("title")?,
            price: fields.optional("price")?,
            url: fields.optional("detail_url")?,
        })
    }
}
fn decode_page(
    body: &[u8],
    requested_page: i64,
    keys: &Credentials,
) -> Option<QueryAttempt<ProductSearchPage>> {
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    let code = envelope.optional::<String>("error_code").ok()??;
    let items = envelope.optional::<Items>("items").ok()?;
    let decision = match code.as_str() {
        "" => return None,
        "0000" => {
            let items = items?;
            let total = items.total?;
            let rows = items.rows?;
            let page_number = items.page?.parse::<i64>().ok()?;
            if total < 0 || rows.len() > 40 || page_number < 1 {
                return None;
            }
            let mut products = Vec::with_capacity(rows.len());
            for row in rows {
                let row = row?;
                products.push(ProductSearchItem {
                    product_id: row.id.filter(|v| !v.is_empty())?,
                    title: row.title.filter(|v| !v.is_empty())?,
                    price: row.price.filter(|v| !v.is_empty())?,
                    detail_url: row.url.filter(|v| !v.is_empty())?,
                });
            }
            if products.iter().any(|product| {
                [
                    &product.product_id,
                    &product.title,
                    &product.price,
                    &product.detail_url,
                ]
                .iter()
                .any(|field| {
                    field.contains(keys.api_key.reveal())
                        || field.contains(keys.api_secret.reveal())
                })
            }) {
                return Some(rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Onebound product contained a credential",
                ));
            }
            QueryAttempt::branch(
                "listed",
                ProductSearchPage {
                    page_number,
                    total,
                    products,
                },
                Receipt::default(),
                None,
            )
        }
        "2000" => QueryAttempt::branch(
            "listed",
            ProductSearchPage {
                page_number: requested_page,
                ..Default::default()
            },
            Receipt::default(),
            None,
        ),
        "4000" | "4001" | "4002" | "4009" | "4017" | "5000" => retry(
            FailureKind::Availability,
            "Onebound is temporarily unavailable",
            0.0,
        ),
        "4008" => retry(
            FailureKind::RateLimit,
            "Onebound concurrency limit reached",
            0.0,
        ),
        "4004" | "4005" => rejected(
            "providerRejected",
            FailureKind::Authentication,
            "Onebound rejected the credentials",
        ),
        "4006" | "4007" | "4012" | "4013" | "4016" => rejected(
            "providerRejected",
            FailureKind::Authorization,
            "Onebound rejected the plan or quota",
        ),
        _ => rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Onebound rejected the search",
        ),
    };
    Some(decision)
}
fn valid_text(value: &str) -> bool {
    !value.is_empty() && value == value.trim() && !value.chars().any(char::is_control)
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ProductSearchPage> {
    QueryAttempt::branch(
        branch,
        ProductSearchPage::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"onebound", "searchProducts", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ProductSearchPage> {
    QueryAttempt::retry(
        Failure::new(kind, r"onebound", "searchProducts", message),
        delay,
    )
}
