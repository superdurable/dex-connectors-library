// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Qince department catalog from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::DirectoryFields as WireFields;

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

/// Request the organization directory visible to the connection.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct ListDepartmentsInput {}
/// The authorized department directory.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ListDepartmentsOutput {
    /// Departments in provider order.
    pub departments: Vec<Department>,
}
/// Public metadata for one department.
#[derive(Clone, Deserialize, Serialize)]
pub struct Department {
    /// Department identifier.
    pub id: String,
    /// Department display name.
    pub name: String,
    /// Provider department code.
    pub code: String,
    /// Whether the department is active.
    pub active: bool,
}
/// Settings for a single provider request.
pub struct Config {
    /// Official OpenAPI HTTPS origin from the enterprise authorization page. Required.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: String::new(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Nineteen-character enterprise OpenID.
    pub open_id: String,
    /// Secret used to sign each request.
    pub app_key: SecretString,
}
/// Bound department query. Construct once and share the HTTP client across calls.
pub struct ListDepartmentsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    message_id: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
    max_response_bytes: usize,
}

impl ListDepartmentsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("qince", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Qince connection is missing")?;
        if entry.provider != "qince" {
            return Err("Qince project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Qince origin")?.to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Qince timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Qince response size setting")?
                }
                _ => return Err("unknown Qince setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Qince credential fields".into());
                }
                let open_id = fields
                    .get("open_id")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Missing Qince OpenID")?;
                let app_key = fields
                    .get("app_key")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Missing Qince signing key")?;
                Ok(Credentials {
                    open_id: open_id.to_owned(),
                    app_key: SecretString::new(app_key),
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
        let http = ProviderHttpClient::new(config.timeout, AddressPolicy::PublicHttps)?;
        Self::with_base_url(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
        )
    }

    /// Bind a configured provider base URL, explicit transport and positive response limit in bytes.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        Self::with_signing_sources(
            credentials,
            http,
            max_response_bytes,
            base_url,
            Arc::new(SystemTime::now),
            Arc::new(|| {
                let mut bytes = [0; 16];
                getrandom::fill(&mut bytes).ok()?;
                Some(bytes)
            }),
        )
    }
    /// Bind an explicit clock and 16-byte message ID source for deterministic signed requests.
    /// Returning None from the ID source selects the availability defect before dispatch.
    pub fn with_signing_sources(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
        message_id: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        let endpoint = sdk::providerhttp::validate_base_url(base_url)?;
        let uri =
            url::Url::parse(&endpoint).map_err(|_| ValidationError::new("Invalid Qince origin"))?;
        let authority = endpoint.strip_prefix("https://").unwrap_or("");
        let host = authority.split(':').next().unwrap_or("");
        if authority.contains(['/', '\\'])
            || uri.host_str() != Some(host)
            || uri.scheme() != "https"
            || uri.path() != "/"
            || !(host == "openapi.qince.com"
                || host.starts_with("openapi.") && host.ends_with(".qince.com"))
        {
            return Err(ValidationError::new(
                "Qince requires an official HTTPS OpenAPI origin",
            ));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Qince response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            endpoint,
            clock,
            message_id,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListDepartmentsOperation {
    type Input = ListDepartmentsInput;
    type Output = ListDepartmentsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDepartments::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let keys = match self.credentials.resolve(call) {
            Ok(keys) if valid_key(&keys.open_id, 19) && valid_key(keys.app_key.reveal(), 18) => {
                keys
            }
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Qince credentials are unavailable or invalid",
                );
            }
        };
        let Some(entropy) = (self.message_id)() else {
            return rejected(
                "defect",
                FailureKind::Availability,
                "Cannot create Qince message ID",
            );
        };
        let id = entropy
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect::<String>();
        let millis = match (self.clock)().duration_since(SystemTime::UNIX_EPOCH) {
            Ok(duration) => duration.as_millis() as i128,
            Err(error) => -(error.duration().as_nanos().div_ceil(1_000_000) as i128),
        };
        let digest = md5::compute(format!("{{}}|{}|{millis}", keys.app_key.reveal()));
        let request = ProviderHttpRequest::new(
            "POST",
            format!(
                "{}/api/organization/v1/queryOrganization/{}/{millis}/{digest:x}/{id}",
                self.endpoint, keys.open_id
            ),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body("{}");
        match self.send(&request) {
            Ok(body) => {
                decode_departments(&body, &id, keys.app_key.reveal()).unwrap_or_else(invalid)
            }
            Err(attempt) => *attempt,
        }
    }
}
impl ListDepartmentsOperation {
    fn send(
        &self,
        request: &ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListDepartmentsOutput>>> {
        let mut response = self.http.send_traced(request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Qince request failed",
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
                "Qince temporarily unavailable",
                delay,
            )));
        }
        let body = read_bounded_body(&mut response, self.max_response_bytes).map_err(|error| {
            Box::new(match error {
                ProviderHttpError::BodyTooLarge(_) => rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Qince response exceeded the configured limit",
                ),
                _ => retry(
                    FailureKind::Availability,
                    "Qince response was interrupted",
                    0.0,
                ),
            })
        })?;
        if status != 200 {
            return Err(Box::new(rejected(
                "providerRejected",
                if status == 403 {
                    FailureKind::Authorization
                } else if status == 401 {
                    FailureKind::Authentication
                } else {
                    FailureKind::ProviderRejection
                },
                "Qince rejected the request",
            )));
        }
        Ok(body)
    }
}
/// Bind the department operation to its branch targets and validate the Step configuration.
pub fn new_list_departments_step<Input>(
    config: QueryStepConfig<Input, ListDepartmentsOperation>,
) -> Result<QueryStep<Input, ListDepartmentsOperation>, ValidationError> {
    if config.connection.provider != r"qince" {
        return Err(ValidationError::new("Qince connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str, length: usize) -> bool {
    key.len() == length && key.bytes().all(|b| b.is_ascii_alphanumeric())
}
fn invalid() -> QueryAttempt<ListDepartmentsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Qince response",
    )
}
fn valid_text(value: &str, limit: usize, secret: &str) -> bool {
    !value.is_empty()
        && value.chars().count() <= limit
        && value.trim() == value
        && !value.contains(['\r', '\n', '\0'])
        && !value.contains(secret)
}
fn decode_departments(
    body: &[u8],
    id: &str,
    secret: &str,
) -> Option<QueryAttempt<ListDepartmentsOutput>> {
    use serde_json::value::RawValue;
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    if envelope.optional::<String>("msg_id").ok()?? != id {
        return None;
    }
    let return_code = envelope.raw("return_code")?;
    if return_code.get() != "0"
        && serde_json::from_str::<String>(return_code.get())
            .ok()
            .as_deref()
            != Some("0")
    {
        return Some(rejected(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Qince rejected the department query",
        ));
    }
    let data = envelope.optional::<Box<RawValue>>("response_data").ok()??;
    let records: Vec<WireFields> = if data.get().starts_with('"') {
        serde_json::from_str(&serde_json::from_str::<String>(data.get()).ok()?).ok()?
    } else {
        serde_json::from_str(data.get()).ok()?
    };
    if records.len() > 10000 {
        return None;
    }
    let mut departments = Vec::with_capacity(records.len());
    for item in records {
        let id = item.optional::<String>("id").ok()??;
        let code = item.optional::<String>("org_code").ok()??;
        let name = item.optional::<String>("org_name").ok()??;
        let status = item.optional::<String>("org_status").ok()??;
        if !valid_text(&id, 32, secret)
            || !valid_text(&code, 100, secret)
            || !valid_text(&name, 100, secret)
            || !matches!(status.as_str(), "0" | "1")
        {
            return None;
        }
        departments.push(Department {
            id,
            code,
            name,
            active: status == "1",
        });
    }
    Some(QueryAttempt::branch(
        "listed",
        ListDepartmentsOutput { departments },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListDepartmentsOutput> {
    QueryAttempt::branch(
        branch,
        ListDepartmentsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"qince", "listDepartments", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListDepartmentsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"qince", "listDepartments", message),
        delay,
    )
}
