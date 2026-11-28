// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Bmob class count from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::WireFields;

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

/// Select one Bmob class for a count-only query.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct CountClassObjectsInput {
    /// Case-sensitive Bmob class name from the application's Data console.
    pub class_name: String,
}
/// Aggregate counters returned by the provider.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct CountClassObjectsOutput {
    /// Number of objects in the requested class.
    pub count: i64,
}
/// Settings for a single provider request.
pub struct Config {
    /// Required API base URL from the Bmob application settings.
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
            max_response_bytes: 65536,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
#[derive(Clone)]
pub struct Credentials {
    /// Application identifier used in the Bmob request header.
    pub application_id: SecretString,
    /// REST API key for the selected application.
    pub rest_api_key: SecretString,
}
/// Bound class count query. Construct once and share the HTTP client across calls.
pub struct CountClassObjectsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl CountClassObjectsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("bmob", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Bmob connection is missing")?;
        if entry.provider != "bmob" {
            return Err("Bmob project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("Invalid Bmob base URL")?.to_owned()
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Bmob timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Bmob response size setting")?
                }
                _ => return Err("unknown Bmob setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("Invalid Bmob credential fields".into());
                }
                let application_id = fields
                    .get("application_id")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Invalid Bmob application ID")?;
                let rest_api_key = fields
                    .get("rest_api_key")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("Invalid Bmob REST API key")?;
                Ok(Credentials {
                    application_id: SecretString::new(application_id),
                    rest_api_key: SecretString::new(rest_api_key),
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
        Self::with_base_url(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
        )
    }

    /// Bind a trusted provider base URL, injected transport, and positive response size limit in bytes.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        let endpoint = sdk::providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Bmob response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            http,
            endpoint,
            max_response_bytes,
        })
    }
}

impl Query for CountClassObjectsOperation {
    type Input = CountClassObjectsInput;
    type Output = CountClassObjectsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::CountClassObjects::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let name = &input.class_name;
        if !name.as_bytes().first().is_some_and(u8::is_ascii_alphabetic)
            || name.len() > 128
            || !name.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
        {
            return rejected("defect", FailureKind::Validation, "Invalid Bmob class name");
        }
        let keys = match self.credentials.resolve(call) {
            Ok(keys)
                if valid_key(keys.application_id.reveal())
                    && valid_key(keys.rest_api_key.reveal()) =>
            {
                keys
            }
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Bmob credentials",
                );
            }
        };
        let request = ProviderHttpRequest::new(
            "GET",
            format!("{}/1/classes/{}?count=1&limit=0", self.endpoint, name),
        )
        .header("Accept", "application/json")
        .header("X-Bmob-Application-Id", keys.application_id.reveal())
        .header("X-Bmob-Rest-Api-Key", keys.rest_api_key.reveal());
        self.read_response(&request)
    }
}
impl CountClassObjectsOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
    ) -> QueryAttempt<CountClassObjectsOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Bmob request failed", 0.0),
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
                "Bmob temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Bmob response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Availability, "Bmob response interrupted", 0.0);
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
                "Bmob rejected the request",
            );
        }
        decode_counts(&body).unwrap_or_else(invalid)
    }
}
/// Bind the class count query to its branch targets and validate the Step configuration.
pub fn new_count_class_objects_step<Input>(
    config: QueryStepConfig<Input, CountClassObjectsOperation>,
) -> Result<QueryStep<Input, CountClassObjectsOperation>, ValidationError> {
    if config.connection.provider != r"bmob" {
        return Err(ValidationError::new("Bmob connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    !key.is_empty() && key.len() <= 512 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<CountClassObjectsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Bmob response",
    )
}
fn decode_counts(body: &[u8]) -> Option<QueryAttempt<CountClassObjectsOutput>> {
    let envelope: WireFields = serde_json::from_slice(body).ok()?;
    let count = envelope.integer("count").ok()??;
    let records = envelope
        .optional::<Vec<serde::de::IgnoredAny>>("results")
        .ok()??;
    if count < 0 || !records.is_empty() {
        return None;
    }
    Some(QueryAttempt::branch(
        "counted",
        CountClassObjectsOutput { count },
        Receipt::default(),
        None,
    ))
}
fn rejected(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<CountClassObjectsOutput> {
    QueryAttempt::branch(
        branch,
        CountClassObjectsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"bmob", "countClassObjects", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<CountClassObjectsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"bmob", "countClassObjects", message),
        delay,
    )
}
