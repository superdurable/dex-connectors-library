// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Agora running agents from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::AgentFields as WireFields;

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

/// The listRunningAgents query takes an empty object.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ListRunningAgentsInput {}
/// A running Conversational AI agent.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct RunningAgent {
    /// Provider-assigned agent ID.
    pub agent_id: String,
    /// Status reported by Agora.
    pub status: String,
    /// Creation time in Unix seconds.
    pub start_timestamp: i64,
}
/// One page of running agents in provider order.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct RunningAgents {
    /// Number of agents on the page.
    pub count: i64,
    /// Agents reported by the project.
    pub agents: Vec<RunningAgent>,
    /// Total number of matching agents across pages.
    pub total: i64,
    /// Cursor for the next page, empty when absent.
    pub cursor: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// API host root. Defaults to the public Agora endpoint.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.agora.io".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 65536,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Project App ID as 32 hexadecimal characters.
    pub app_id: String,
    /// Printable ASCII username of the RESTful API key.
    pub customer_id: String,
    /// Password paired with the RESTful API key.
    pub customer_secret: SecretString,
}
/// Bound running agents query. Construct once and share the HTTP client across calls.
pub struct ListRunningAgentsOperation {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl ListRunningAgentsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("agora", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Agora connection is missing")?;
        if entry.provider != "agora" {
            return Err("Agora project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Agora API root")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Agora timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Agora response size setting")?
                }
                _ => return Err("unknown Agora setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("Invalid Agora credential fields".into());
                }
                let field = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Agora credential")
                };
                Ok(Credentials {
                    app_id: field("appId")?.into(),
                    customer_id: field("customerId")?.into(),
                    customer_secret: SecretString::new(field("customerSecret")?),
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
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            credentials,
            http,
            config.max_response_bytes,
        )
    }

    /// Bind a caller-supplied transport and a host root and a positive byte limit.
    pub fn with_http_client(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Agora response size limit must be positive",
            ));
        }
        let base_url = sdk::providerhttp::validate_base_url(base_url)?;
        if base_url
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new("Agora API URL must be a host root"));
        }
        Ok(Self {
            base_url,
            credentials,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListRunningAgentsOperation {
    type Input = ListRunningAgentsInput;
    type Output = RunningAgents;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListRunningAgents::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let account = match self.credentials.resolve(call) {
            Ok(account) if valid_credentials(&account) => account,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Agora credentials are unavailable or invalid",
                );
            }
        };
        let pair = format!(
            "{}:{}",
            account.customer_id,
            account.customer_secret.reveal()
        );
        let request = ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/api/conversational-ai-agent/v2/projects/{}/agents",
                self.base_url, account.app_id
            ),
        )
        .header("Accept", "application/json")
        .header("Authorization", format!("Basic {}", STANDARD.encode(pair)));
        self.read_response(&request)
    }
}
impl ListRunningAgentsOperation {
    fn read_response(&self, request: &ProviderHttpRequest) -> QueryAttempt<RunningAgents> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, "Agora request failed", 0.0),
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
                "Agora temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Agora response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Transport, "Agora response interrupted", 0.0);
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Agora rejected the agent list request",
            );
        }
        decode_page(&body)
            .map(|output| QueryAttempt::branch("listed", output, Receipt::default(), None))
            .unwrap_or_else(invalid)
    }
}
/// Bind the running agents query to its branch targets and validate the Step configuration.
pub fn new_list_running_agents_step<Input>(
    config: QueryStepConfig<Input, ListRunningAgentsOperation>,
) -> Result<QueryStep<Input, ListRunningAgentsOperation>, ValidationError> {
    if config.connection.provider != r"agora" {
        return Err(ValidationError::new("Agora connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_credentials(account: &Credentials) -> bool {
    account.app_id.len() == 32
        && account.app_id.bytes().all(|ch| ch.is_ascii_hexdigit())
        && (1..=128).contains(&account.customer_id.len())
        && account
            .customer_id
            .bytes()
            .all(|ch| (33..=126).contains(&ch) && ch != b':')
        && !account.customer_secret.reveal().is_empty()
}
fn invalid() -> QueryAttempt<RunningAgents> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Agora response",
    )
}
fn decode_page(body: &[u8]) -> Option<RunningAgents> {
    let envelope: WireFields = serde_json::from_str(std::str::from_utf8(body).ok()?).ok()?;
    if envelope.optional::<String>("status").ok()?? != "ok" {
        return None;
    }
    let data = envelope.optional::<WireFields>("data").ok()??;
    let meta = envelope.optional::<WireFields>("meta").ok()??;
    let rows = data.optional::<Vec<WireFields>>("list").ok()??;
    let count = data.integer("count").ok()?.unwrap_or_default();
    let total = meta.integer("total").ok()?.unwrap_or_default();
    if rows.len() > 20 || count != rows.len() as i64 || total < count {
        return None;
    }
    let mut agents = Vec::with_capacity(rows.len());
    for row in rows {
        let agent_id = row.optional::<String>("agent_id").ok()??;
        let status = row.optional::<String>("status").ok()??;
        let start_timestamp = row.integer("start_ts").ok()??;
        if agent_id.is_empty() || status != "RUNNING" || start_timestamp <= 0 {
            return None;
        }
        agents.push(RunningAgent {
            agent_id,
            status,
            start_timestamp,
        });
    }
    Some(RunningAgents {
        count,
        agents,
        total,
        cursor: meta.optional::<String>("cursor").ok()?.unwrap_or_default(),
    })
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<RunningAgents> {
    QueryAttempt::branch(
        branch,
        RunningAgents::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"agora", "listRunningAgents", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<RunningAgents> {
    QueryAttempt::retry(
        Failure::new(kind, r"agora", "listRunningAgents", message),
        delay,
    )
}
