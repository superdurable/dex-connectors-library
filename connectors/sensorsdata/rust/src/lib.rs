// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Sensors Data campaign catalog from a Dex Query Step.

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

/// Select one campaign page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListCampaignsInput {
    /// Zero-based page number from zero through 100000.
    pub page_num: i64,
    /// Number of campaigns per page from 1 through 1000. Zero selects 20.
    pub page_size: i64,
}
/// One page of channel campaign metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ListCampaignsOutput {
    /// Campaigns in provider order.
    pub campaigns: Vec<Campaign>,
    /// Total campaign count across pages.
    pub total_rows: i64,
    /// Number of pages reported by Sensors Data.
    pub total_pages: i64,
    /// Page number reported by Sensors Data.
    pub page_num: i64,
    /// Page size reported by Sensors Data.
    pub page_size: i64,
}
/// Summary of one channel campaign.
#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Campaign {
    /// Provider campaign name.
    pub name: String,
    /// Number of links in this campaign.
    pub link_count: i64,
    /// Latest use time in provider format, empty when absent.
    pub latest_use_time: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Required deployment origin without a path.
    pub base_url: String,
    /// Required project English name from the Analytics browser URL.
    pub project_name: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: String::new(),
            project_name: String::new(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound campaign query. Construct once and share the HTTP client across calls.
pub struct ListCampaignsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    project_name: String,
    max_response_bytes: usize,
}

impl ListCampaignsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("sensorsdata", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Sensors Data connection is missing")?;
        if entry.provider != "sensorsdata" {
            return Err("Sensors Data project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "projectName" => {
                    config.project_name = value
                        .as_str()
                        .ok_or("invalid Sensors Data project setting")?
                        .to_owned()
                }
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Sensors Data API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Sensors Data timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Sensors Data response size setting")?
                }
                _ => return Err("unknown Sensors Data setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Sensors Data credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Sensors Data API token".into())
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
            &config.project_name,
        )
    }

    /// Bind the deployment origin, a caller-supplied transport and a positive byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        project_name: &str,
    ) -> Result<Self, ValidationError> {
        let origin = sdk::providerhttp::validate_base_url(base_url)?;
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new(
                "Sensors Data requires a deployment origin without a path",
            ));
        }
        if project_name.is_empty()
            || project_name.len() > 128
            || !project_name
                .bytes()
                .all(|c| c.is_ascii_alphanumeric() || matches!(c, b'_' | b'-'))
        {
            return Err(ValidationError::new("Invalid Sensors Data project name"));
        }
        let endpoint = format!("{origin}/api/v3/analytics/v1/channel/campaigns/list");
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Sensors Data response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            endpoint,
            project_name: project_name.to_owned(),
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListCampaignsOperation {
    type Input = ListCampaignsInput;
    type Output = ListCampaignsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCampaigns::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Sensors Data API token",
                );
            }
        };
        let page_num = input.page_num;
        let page_size = if input.page_size == 0 {
            20
        } else {
            input.page_size
        };
        if !(0..=100000).contains(&page_num) || !(1..=1000).contains(&page_size) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid Sensors Data campaign page",
            );
        }
        let request = ProviderHttpRequest::new("POST", self.endpoint.clone())
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
            .header("Api-Key", token.reveal())
            .header("Sensorsdata-Project", &self.project_name)
            .body(
                serde_json::to_vec(&serde_json::json!({"page_num":page_num,"page_size":page_size}))
                    .expect("numeric pagination is valid JSON"),
            );
        let body = match self.send(&request) {
            Ok(bytes) => bytes,
            Err(attempt) => return *attempt,
        };
        decode_campaigns(&body, page_size).unwrap_or_else(invalid)
    }
}
impl ListCampaignsOperation {
    fn send(
        &self,
        request: &ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListCampaignsOutput>>> {
        let mut response = self.http.send_traced(request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Sensors Data request failed",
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
                "Sensors Data temporarily unavailable",
                delay,
            )));
        }
        let body = read_bounded_body(&mut response, self.max_response_bytes).map_err(|error| {
            Box::new(match error {
                ProviderHttpError::BodyTooLarge(_) => rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Sensors Data response exceeded the configured limit",
                ),
                _ => retry(
                    FailureKind::Availability,
                    "Sensors Data response was interrupted",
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
                "Sensors Data rejected the request",
            )));
        }
        Ok(body)
    }
}
/// Bind the campaign operation to its branch targets and validate the Step configuration.
pub fn new_list_campaigns_step<Input>(
    config: QueryStepConfig<Input, ListCampaignsOperation>,
) -> Result<QueryStep<Input, ListCampaignsOperation>, ValidationError> {
    if config.connection.provider != r"sensorsdata" {
        return Err(ValidationError::new(
            "Sensors Data connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    key.len() == 35 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ListCampaignsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Sensors Data response",
    )
}
fn decode_campaigns(body: &[u8], requested_size: i64) -> Option<QueryAttempt<ListCampaignsOutput>> {
    let envelope: WireFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = envelope.optional::<String>("code").ok()??;
    let data = envelope.optional::<WireFields>("data").ok()?;
    let page = data.unwrap_or_default();
    let items = page
        .optional::<Vec<Option<WireFields>>>("campaign_details")
        .ok()?
        .unwrap_or_default();
    let total_pages = page.optional::<i64>("total_page").ok()?;
    let page_num = page.optional::<i64>("page_num").ok()?;
    let page_size = page.optional::<i64>("page_size").ok()?;
    let mut campaigns = Vec::with_capacity(items.len());
    let mut valid_items = true;
    for item in items {
        let fields = item.unwrap_or_default();
        let name = fields
            .optional::<String>("campaign_name")
            .ok()?
            .unwrap_or_default();
        let links = fields.optional::<i64>("branch_num").ok()?;
        let latest_use_time = fields
            .optional::<String>("latest_use_time")
            .ok()?
            .unwrap_or_default();
        valid_items &= !name.is_empty()
            && name.len() <= 1024
            && links.is_some_and(|count| count >= 0)
            && latest_use_time.len() <= 64;
        campaigns.push(Campaign {
            name,
            link_count: links.unwrap_or_default(),
            latest_use_time,
        });
    }
    if code.is_empty() {
        return None;
    }
    if code != "SUCCESS" {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Sensors Data rejected the campaign query",
        ));
    }
    let total_rows = match page.optional::<String>("total_rows") {
        Ok(text) => text?.parse::<i64>().ok()?,
        Err(_) => page.optional::<i64>("total_rows").ok()??,
    };
    let (total_pages, page_num, page_size) = (total_pages?, page_num?, page_size?);
    if total_rows < 0
        || total_pages < 0
        || page_num < 0
        || !(1..=1000).contains(&page_size)
        || !valid_items
        || campaigns.len() > requested_size as usize
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "listed",
        ListCampaignsOutput {
            campaigns,
            total_rows,
            total_pages,
            page_num,
            page_size,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListCampaignsOutput> {
    QueryAttempt::branch(
        branch,
        ListCampaignsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"sensorsdata", "listCampaigns", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListCampaignsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"sensorsdata", "listCampaigns", message),
        delay,
    )
}
