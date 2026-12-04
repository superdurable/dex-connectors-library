// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the EMQX Cloud deployments from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::DeploymentFields as WireFields;

use base64::{Engine, engine::general_purpose::STANDARD};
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

/// The listDeployments query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ListDeploymentsInput {}
/// Scoped metadata for an EMQX Cloud deployment.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Deployment {
    /// Provider-assigned deployment ID.
    pub deployment_id: String,
    /// Deployment name shown in the console.
    pub deployment_name: String,
    /// Deployment plan type.
    pub deployment_type: String,
    /// Containing project name.
    pub project_name: String,
    /// Provider region label.
    pub region: String,
    /// Deployment lifecycle state.
    pub status: String,
    /// EMQX version label.
    pub version: String,
    /// Cloud platform label.
    pub platform: String,
    /// Connection capacity.
    pub connections: i64,
    /// Transactions per second capacity.
    pub tps: i64,
    /// Provider creation time string.
    pub created_at: String,
}
/// Deployments visible to the authorized Platform API key in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ListDeploymentsOutput {
    /// Scoped deployment metadata, empty when the key sees no deployments.
    pub deployments: Vec<Deployment>,
}
/// Settings for a single provider request.
pub struct Config {
    /// Required HTTPS endpoint from the console ending in /public_api/v1.
    pub platform_endpoint: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            platform_endpoint: String::new(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 1048576,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Secret Platform API key used as the Basic username.
    pub platform_api_key: SecretString,
    /// Secret used as the Basic password.
    pub platform_api_secret: SecretString,
}
/// Bound deployments query. Construct once and share the HTTP client across calls.
pub struct ListDeploymentsOperation {
    platform_endpoint: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl ListDeploymentsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("emq", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("EMQX Cloud connection is missing")?;
        if entry.provider != "emq" {
            return Err("EMQX Cloud project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "platformEndpoint" | "timeout" | "maxResponseBytes"
                    if value.as_str() == Some("") => {}
                "platformEndpoint" => {
                    config.platform_endpoint =
                        value.as_str().ok_or("invalid EMQX Cloud API root")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid EMQX Cloud timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid EMQX Cloud response size setting")?
                }
                _ => return Err("unknown EMQX Cloud setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid EMQX Cloud credential fields".into());
                }
                let field = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing EMQX Cloud credential")
                };
                Ok(Credentials {
                    platform_api_key: SecretString::new(field("platform_api_key")?),
                    platform_api_secret: SecretString::new(field("platform_api_secret")?),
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
        let policy = if config.platform_endpoint.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.platform_endpoint,
            credentials,
            http,
            config.max_response_bytes,
        )
    }

    /// Bind a scoped endpoint and transport with a byte limit from one byte through sixteen MiB.
    pub fn with_http_client(
        platform_endpoint: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
            return Err(ValidationError::new(
                "EMQX Cloud response size limit must be positive",
            ));
        }
        if platform_endpoint
            .split_once("://")
            .and_then(|(_, authority)| authority.split_once('/'))
            .map(|(_, path)| path)
            != Some("public_api/v1")
        {
            return Err(ValidationError::new(
                "EMQX Cloud Platform endpoint must end in /public_api/v1",
            ));
        }
        let platform_endpoint = sdk::providerhttp::validate_base_url(platform_endpoint)?;
        let url = url::Url::parse(&platform_endpoint)
            .map_err(|_| ValidationError::new("invalid EMQX Cloud Platform endpoint"))?;
        if url.scheme() == "http"
            && !matches!(url.host_str(), Some("localhost" | "127.0.0.1" | "[::1]"))
        {
            return Err(ValidationError::new(
                "HTTP Platform endpoints must use localhost or loopback",
            ));
        }
        Ok(Self {
            platform_endpoint,
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListDeploymentsOperation {
    type Input = ListDeploymentsInput;
    type Output = ListDeploymentsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDeployments::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let account = match self.credentials.resolve(call) {
            Ok(account) if valid_credentials(&account) => account,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "EMQX Cloud credentials are unavailable or invalid",
                );
            }
        };
        let pair = format!(
            "{}:{}",
            account.platform_api_key.reveal(),
            account.platform_api_secret.reveal()
        );
        let request =
            ProviderHttpRequest::new("GET", format!("{}/deployments", self.platform_endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Basic {}", STANDARD.encode(pair)));
        self.read_response(&request)
    }
}
impl ListDeploymentsOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<ListDeploymentsOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "EMQX Cloud request failed", 0.0),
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
                "EMQX Cloud temporarily unavailable",
                delay,
            );
        }
        if status != 200 {
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return rejected(
                "providerRejected",
                kind,
                "EMQX Cloud rejected the deployment request",
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "EMQX Cloud response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "EMQX Cloud response interrupted",
                    0.0,
                );
            }
        };
        decode_page(&body)
            .map(|output| QueryAttempt::branch("listed", output, Receipt::default(), None))
            .unwrap_or_else(invalid)
    }
}
/// Bind the deployments query to its branch targets and validate the Step configuration.
pub fn new_list_deployments_step<Input>(
    config: QueryStepConfig<Input, ListDeploymentsOperation>,
) -> Result<QueryStep<Input, ListDeploymentsOperation>, ValidationError> {
    if config.connection.provider != r"emq" {
        return Err(ValidationError::new(
            "EMQX Cloud connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}

fn valid_credentials(account: &Credentials) -> bool {
    fn printable(value: &str) -> bool {
        (1..=512).contains(&value.len()) && value.bytes().all(|ch| (33..=126).contains(&ch))
    }
    printable(account.platform_api_key.reveal())
        && !account.platform_api_key.reveal().contains(':')
        && printable(account.platform_api_secret.reveal())
}
fn invalid() -> QueryAttempt<ListDeploymentsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid EMQX Cloud response",
    )
}
fn decode_page(body: &[u8]) -> Option<ListDeploymentsOutput> {
    let rows: Vec<WireFields> = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let mut deployments = Vec::with_capacity(rows.len());
    for row in rows {
        let deployment = Deployment {
            deployment_id: row.optional::<String>("deploymentid").ok()??,
            deployment_name: row.optional::<String>("deploymentname").ok()??,
            deployment_type: row.optional::<String>("deploymenttype").ok()??,
            project_name: row
                .optional::<String>("projectname")
                .ok()?
                .unwrap_or_default(),
            region: row.optional::<String>("region").ok()?.unwrap_or_default(),
            status: row.optional::<String>("status").ok()??,
            version: row.optional::<String>("version").ok()?.unwrap_or_default(),
            platform: row.optional::<String>("platform").ok()?.unwrap_or_default(),
            connections: row.integer("connections").ok()??,
            tps: row.integer("tps").ok()??,
            created_at: row.optional::<String>("createat").ok()?.unwrap_or_default(),
        };
        if deployment.deployment_id.is_empty()
            || deployment.deployment_name.is_empty()
            || deployment.deployment_type.is_empty()
            || deployment.status.is_empty()
            || deployment.connections < 0
            || deployment.tps < 0
        {
            return None;
        }
        deployments.push(deployment);
    }
    Some(ListDeploymentsOutput { deployments })
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListDeploymentsOutput> {
    QueryAttempt::branch(
        branch,
        ListDeploymentsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"emq", "listDeployments", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListDeploymentsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"emq", "listDeployments", message),
        delay,
    )
}
