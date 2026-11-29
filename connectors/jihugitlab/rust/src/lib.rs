// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the JiHu GitLab project catalog from a Dex Query Step.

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

/// Select one project page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListMemberProjectsInput {
    /// page is the one-based project page number.
    pub page: i64,
    /// perPage is the number of projects requested, from 1 to 100.
    pub per_page: i64,
}
/// One page of project metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListMemberProjectsOutput {
    /// projects are the returned projects in provider order.
    pub projects: Vec<MemberProject>,
    /// nextPage is the next one-based page number, or zero if the page is terminal.
    pub next_page: i64,
}
/// Public metadata for one member project.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MemberProject {
    /// id is the project ID.
    pub id: i64,
    /// name is the project name.
    pub name: String,
    /// path is the project path with namespace.
    pub path: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Required deployment origin without a path.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://jihulab.com".into(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound project query. Construct once and share the HTTP client across calls.
pub struct ListMemberProjectsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl ListMemberProjectsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("jihugitlab", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("JiHu GitLab connection is missing")?;
        if entry.provider != "jihugitlab" {
            return Err("JiHu GitLab project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes"
                    if value.is_null() || value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid JiHu GitLab API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid JiHu GitLab timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid JiHu GitLab response size setting")?
                }
                _ => return Err("unknown JiHu GitLab setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid JiHu GitLab credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing JiHu GitLab API token".into())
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
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new(
                "JiHu GitLab requires a deployment origin without a path",
            ));
        }
        let endpoint = origin;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "JiHu GitLab response size limit must be positive",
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

impl Query for ListMemberProjectsOperation {
    type Input = ListMemberProjectsInput;
    type Output = ListMemberProjectsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListMemberProjects::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid JiHu GitLab API token",
                );
            }
        };
        let page = if input.page == 0 { 1 } else { input.page };
        let size = if input.per_page == 0 {
            20
        } else {
            input.per_page
        };
        if !(1..=50000).contains(&page) || !(1..=100).contains(&size) {
            return rejected(
                "defect",
                FailureKind::Validation,
                "Invalid JiHu GitLab pagination",
            );
        }
        let request = ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/api/v4/projects?membership=true&page={page}&per_page={size}",
                self.endpoint
            ),
        )
        .header("Accept", "application/json")
        .header("Private-Token", token.reveal());
        self.read_response(&request, page, size, token.reveal())
    }
}
impl ListMemberProjectsOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        page: i64,
        size: i64,
        key: &str,
    ) -> QueryAttempt<ListMemberProjectsOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "JiHu GitLab request failed", 0.0),
        };
        let status = response.status();

        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "JiHu GitLab temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "JiHu GitLab response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "JiHu GitLab response interrupted",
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
                    _ => FailureKind::ProviderRejection,
                },
                "JiHu GitLab rejected the request",
            );
        }
        decode_page(
            &body,
            page,
            size,
            response.headers().get("X-Next-Page").unwrap_or(""),
            key,
        )
        .unwrap_or_else(invalid)
    }
}
/// Bind the project operation to its branch targets and validate the Step configuration.
pub fn new_list_member_projects_step<Input>(
    config: QueryStepConfig<Input, ListMemberProjectsOperation>,
) -> Result<QueryStep<Input, ListMemberProjectsOperation>, ValidationError> {
    if config.connection.provider != r"jihugitlab" {
        return Err(ValidationError::new(
            "JiHu GitLab connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 512 && key.bytes().all(|b| (33..=126).contains(&b))
}
fn invalid() -> QueryAttempt<ListMemberProjectsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid JiHu GitLab response",
    )
}
fn decode_page(
    body: &[u8],
    page: i64,
    size: i64,
    next_header: &str,
    key: &str,
) -> Option<QueryAttempt<ListMemberProjectsOutput>> {
    let rows: Vec<WireFields> = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    if rows.len() > size as usize {
        return None;
    }
    let mut projects = Vec::with_capacity(rows.len());
    for row in rows {
        let id: i64 = row.optional("id").ok()??;
        let name: String = row.optional("name").ok()??;
        let path: String = row.optional("path_with_namespace").ok()??;
        if id <= 0
            || name.is_empty()
            || name.len() > 512
            || path.is_empty()
            || path.len() > 1024
            || path.trim() != path
        {
            return None;
        }
        projects.push(MemberProject { id, name, path });
    }
    let next_page = if next_header.is_empty() {
        0
    } else {
        let next: i64 = next_header.parse().ok()?;
        if next <= page || next > 50000 {
            return None;
        }
        next
    };
    if projects
        .iter()
        .any(|p| p.name.contains(key) || p.path.contains(key))
    {
        return Some(rejected(
            "defect",
            FailureKind::Authentication,
            "JiHu GitLab returned the connection credential",
        ));
    }
    Some(QueryAttempt::branch(
        "listed",
        ListMemberProjectsOutput {
            projects,
            next_page,
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<ListMemberProjectsOutput> {
    QueryAttempt::branch(
        branch,
        ListMemberProjectsOutput::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            r"jihugitlab",
            "listMemberProjects",
            message,
        )),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListMemberProjectsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"jihugitlab", "listMemberProjects", message),
        delay,
    )
}
