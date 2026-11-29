// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Caoliao QR code catalog from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::BalanceFields as WireFields;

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

/// Select one QR code page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListQRCodesInput {
    /// pageSize is 1 to 100; zero uses the provider's default of 20.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// pageToken is the opaque token returned as NextPageToken; blank starts the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}
/// One page of QR code metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListQRCodesOutput {
    /// qrCodes are the returned QR-code summaries, possibly empty.
    pub qr_codes: Vec<QRCodeSummary>,
    /// nextPageToken is the provider cursor; blank indicates no next page.
    pub next_page_token: String,
    /// total is the number of matching QR codes reported by Caoliao.
    pub total: i64,
}
/// Metadata for one QR code.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct QRCodeSummary {
    /// name is the organization's QR-code name.
    pub name: String,
    /// coding identifies the QR code for later provider operations.
    pub coding: String,
}
fn is_zero(n: &i64) -> bool {
    *n == 0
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
            base_url: "https://open.cli.im".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound QR code query. Construct once and share the HTTP client across calls.
pub struct ListQRCodesOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl ListQRCodesOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("caoliao", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Caoliao connection is missing")?;
        if entry.provider != "caoliao" {
            return Err("Caoliao project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Caoliao API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Caoliao timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Caoliao response size setting")?
                }
                _ => return Err("unknown Caoliao setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Caoliao credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Caoliao API token".into())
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
            config.base_url = "https://open.cli.im".into();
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
        Self::with_base_url(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
        )
    }

    /// Bind the deployment origin, a caller-supplied transport and a positive byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        let origin = sdk::providerhttp::validate_base_url(base_url)?;
        if origin != "https://open.cli.im" {
            return Err(ValidationError::new(
                "Caoliao requires its official HTTPS origin",
            ));
        }
        let endpoint = origin;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Caoliao response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            endpoint,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListQRCodesOperation {
    type Input = ListQRCodesInput;
    type Output = ListQRCodesOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListQRCodes::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(0..=100).contains(&input.page_size) || !safe_token(&input.page_token, 4096) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid Caoliao pagination",
            );
        }
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Caoliao API token",
                );
            }
        };
        let mut selection = serde_json::Map::new();
        if input.page_size != 0 {
            selection.insert("page_size".into(), input.page_size.into());
        }
        if !input.page_token.is_empty() {
            selection.insert("page_token".into(), input.page_token.clone().into());
        }
        let request =
            ProviderHttpRequest::new("POST", format!("{}/api/v2/rpc/qrcodes/list", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()))
                .header("Content-Type", "application/json")
                .body(serde_json::Value::Object(selection).to_string());
        self.read_response(&request)
    }
}
impl ListQRCodesOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<ListQRCodesOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Caoliao request failed", 0.0),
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
                "Caoliao temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Caoliao response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Caoliao response interrupted",
                    0.0,
                );
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Caoliao rejected the request",
            );
        }
        decode_page(&body, delay).unwrap_or_else(invalid)
    }
}
/// Bind the QR code operation to its branch targets and validate the Step configuration.
pub fn new_list_qr_codes_step<Input>(
    config: QueryStepConfig<Input, ListQRCodesOperation>,
) -> Result<QueryStep<Input, ListQRCodesOperation>, ValidationError> {
    if config.connection.provider != r"caoliao" {
        return Err(ValidationError::new(
            "Caoliao connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ListQRCodesOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Caoliao response",
    )
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct ProviderPage {
    list: Option<Vec<Option<ProviderCode>>>,
    total: Option<i64>,
    next: Option<String>,
}
impl TryFrom<WireFields> for ProviderPage {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            list: fields.optional("list")?,
            total: fields.optional("total")?,
            next: fields.optional("next_page_token")?,
        })
    }
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct ProviderCode {
    name: Option<String>,
    coding: Option<String>,
}
impl TryFrom<WireFields> for ProviderCode {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            name: fields.optional("name")?,
            coding: fields.optional("coding")?,
        })
    }
}

fn safe_token(value: &str, maximum: usize) -> bool {
    value.len() <= maximum && value.bytes().all(|b| b.is_ascii_graphic())
}
fn decode_page(body: &[u8], delay: f64) -> Option<QueryAttempt<ListQRCodesOutput>> {
    let fields: WireFields = serde_json::from_slice(body).ok()?;
    let code = fields.optional::<i64>("code").ok()??;
    let error_code = fields
        .optional::<i64>("error_code")
        .ok()?
        .unwrap_or_default();
    let data = fields.optional::<ProviderPage>("data").ok()?;
    if code != 0 {
        if code == 429 {
            return Some(retry(
                FailureKind::RateLimit,
                "Caoliao rate limited the request",
                delay,
            ));
        }
        if code == 502 || error_code == 100300 {
            return Some(retry(
                FailureKind::Availability,
                "Caoliao temporarily unavailable",
                delay,
            ));
        }
        let kind = if code == 401 || matches!(error_code, 100315 | 100316) {
            FailureKind::Authentication
        } else {
            FailureKind::ProviderRejection
        };
        return Some(rejected(
            "providerRejected",
            kind,
            "Caoliao rejected the request",
        ));
    }
    let data = data?;
    let rows = data.list?;
    let next_page_token = data.next.unwrap_or_default();
    let total = data.total.unwrap_or_default();
    if rows.len() > 100 || total < 0 || !safe_token(&next_page_token, 4096) {
        return None;
    }
    let mut qr_codes = Vec::with_capacity(rows.len());
    for row in rows {
        let row = row?;
        let name = row.name?;
        let coding = row.coding?;
        if name.is_empty() || name.len() > 1024 || coding.is_empty() || !safe_token(&coding, 256) {
            return None;
        }
        qr_codes.push(QRCodeSummary { name, coding });
    }
    Some(QueryAttempt::branch(
        "listed",
        ListQRCodesOutput {
            qr_codes,
            next_page_token,
            total,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListQRCodesOutput> {
    QueryAttempt::branch(
        branch,
        ListQRCodesOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"caoliao", "listQRCodes", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListQRCodesOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"caoliao", "listQRCodes", message),
        delay,
    )
}
