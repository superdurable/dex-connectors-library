// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    Call, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt, SecretString,
    ValidationError,
    projectconfig::{ConnectionKey, LoadedProject, ProjectCredentialProvider},
    providerhttp::{
        self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
        ResponseHeaders,
    },
};
use serde_json::Value;
use std::{
    collections::BTreeMap,
    error::Error,
    sync::Arc,
    time::{Duration, Instant, SystemTime},
};

pub(crate) const ID: &str = "notion";
const API_BASE: &str = "https://api.notion.com";
const VERSION: &str = "2026-03-11";
const READ_TIMEOUT: Duration = Duration::from_secs(20);
const READ_DEADLINE: Duration = Duration::from_secs(25);
const MAX_ERROR_BYTES: usize = 64 * 1024;

/// Shared Notion connection settings. Empty URLs and zero counts use manifest defaults.
#[derive(Clone, Debug, Default)]
pub struct Config {
    /// Absolute Notion API base URL without the version path. Empty uses Notion's public API.
    pub endpoint: String,
    /// Maximum bytes to keep from a successful response. Zero uses the manifest's safety limit.
    pub max_response_bytes: usize,
    /// Time between row polls. Zero uses the default.
    pub poll_interval: Duration,
    /// Maximum rows requested per poll page. Zero uses the default.
    pub poll_page_size: usize,
}

/// Token stored on the selected Notion connection.
#[derive(Clone)]
pub struct Credentials {
    /// Internal connection or personal access token.
    pub api_token: SecretString,
}

/// Notion provider client with call-time credentials and bounded responses.
pub struct Client {
    endpoint: String,
    response_limit: usize,
    http: ProviderHttpClient,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    now: fn() -> SystemTime,
}

impl Client {
    /// Build a client with a redirect-safe transport for the configured provider.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let endpoint = endpoint(&config.endpoint)?;
        let policy = if endpoint.starts_with("http://") {
            AddressPolicy::LoopbackOnly
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(READ_TIMEOUT, policy)?;
        Self::with_http_client(config, credentials, http, SystemTime::now)
    }

    /// Build a client with an injected provider transport and clock.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        now: fn() -> SystemTime,
    ) -> Result<Self, ValidationError> {
        if (!config.poll_interval.is_zero() && config.poll_interval < Duration::from_secs(5))
            || config.poll_page_size > 100
        {
            return Err(ValidationError::new("invalid Notion polling limits"));
        }
        Ok(Self {
            endpoint: endpoint(&config.endpoint)?,
            response_limit: if config.max_response_bytes == 0 {
                4 << 20
            } else {
                config.max_response_bytes
            },
            http,
            credentials,
            now,
        })
    }

    /// Load one named Notion connection from local or hosted Dex project configuration.
    pub fn from_project(project: &LoadedProject, name: &str) -> Result<Self, Box<dyn Error>> {
        let key = ConnectionKey::new(ID, name);
        let selected = project
            .connection_configuration(&key)
            .ok_or("Notion connection is missing")?;
        if selected.provider != ID {
            return Err("Notion connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in selected.configuration.to_json_object()? {
            if value.is_null() || value.as_str() == Some("") {
                continue;
            }
            match name.as_str() {
                "endpoint" => {
                    config.endpoint = value.as_str().ok_or("invalid Notion endpoint")?.into()
                }
                "maxResponseBytes" => config.max_response_bytes = configuration_count(&value)?,
                "pollPageSize" => config.poll_page_size = configuration_count(&value)?,
                "pollInterval" => {
                    let nanos = value
                        .as_u64()
                        .filter(|nanos| *nanos <= i64::MAX as u64)
                        .ok_or("invalid Notion polling interval")?;
                    config.poll_interval = Duration::from_nanos(nanos);
                }
                _ => return Err("unexpected Notion configuration field".into()),
            }
        }
        let provider = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Notion credential fields".into());
                }
                let value = fields
                    .get("api_token")
                    .and_then(Value::as_str)
                    .ok_or("Missing Notion API token")?;
                Ok(Credentials {
                    api_token: SecretString::new(value),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    pub(crate) fn open(&self, call: &Call<'_>) -> Result<ReadSession<'_>, ReadFailure> {
        let credentials = self
            .credentials
            .resolve(call)
            .map_err(|_| ReadFailure::auth())?;
        if !providerhttp::is_header_safe_credential(credentials.api_token.reveal()) {
            return Err(ReadFailure::auth());
        }
        Ok(ReadSession {
            client: self,
            credentials,
            deadline: Instant::now() + READ_DEADLINE,
        })
    }
}

pub(crate) struct ReadSession<'a> {
    client: &'a Client,
    credentials: Credentials,
    deadline: Instant,
}

impl ReadSession<'_> {
    pub(crate) fn exchange(
        &self,
        method: &str,
        path: &str,
        query: impl IntoIterator<Item = (&'static str, String)>,
        body: Option<Value>,
    ) -> Result<Response, ReadFailure> {
        let mut parameters: BTreeMap<String, Vec<String>> = BTreeMap::new();
        for (name, value) in query {
            parameters.entry(name.into()).or_default().push(value);
        }
        let parameters = providerhttp::encode_query_values(&parameters);
        let mut url = format!("{}/v1{path}", self.client.endpoint);
        if !parameters.is_empty() {
            url.push('?');
            url.push_str(&parameters);
        }
        let token = self.credentials.api_token.reveal();
        let mut request = ProviderHttpRequest::new(method, url)
            .header("Authorization", format!("Bearer {token}"))
            .header("Notion-Version", VERSION)
            .header("Accept", "application/json");
        if let Some(payload) = body {
            request = request.header("Content-Type", "application/json").body(
                serde_json::to_vec(&payload)
                    .map_err(|_| ReadFailure::branch("defect", FailureKind::LocalDefect))?,
            );
        }
        let mut incoming = match self
            .client
            .http
            .send_traced_before(&request, self.deadline.min(Instant::now() + READ_TIMEOUT))
        {
            Ok(incoming) => incoming,
            Err(ProviderHttpError::Transport(error)) if error.status.is_some() => {
                let response = Response::new(
                    error.status.unwrap_or_default(),
                    error.headers.unwrap_or_default(),
                    Vec::new(),
                    token,
                );
                return self.classify(response, Some(FailureKind::Transport));
            }
            Err(_) => return Err(ReadFailure::retry(FailureKind::Transport, 0.0)),
        };
        let status = incoming.status();
        let headers = incoming.headers().clone();
        let limit = if (200..300).contains(&status) {
            self.client.response_limit
        } else {
            MAX_ERROR_BYTES
        };
        let (body, problem) = match providerhttp::read_bounded_body(&mut incoming, limit) {
            Ok(body) if reflects_token(&body, token) => (Vec::new(), Some(FailureKind::Protocol)),
            Ok(body) => (body, None),
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                (Vec::new(), Some(FailureKind::ResponseTooLarge))
            }
            Err(_) => (Vec::new(), Some(FailureKind::Transport)),
        };
        self.classify(Response::new(status, headers, body, token), problem)
    }

    fn classify(
        &self,
        response: Response,
        problem: Option<FailureKind>,
    ) -> Result<Response, ReadFailure> {
        let delay = || {
            providerhttp::parse_retry_after(
                response.headers.get("Retry-After").unwrap_or_default(),
                (self.client.now)(),
            )
        };
        let retry = |kind| Err(ReadFailure::retry(kind, delay()));
        let terminal = |branch, kind| {
            Err(ReadFailure::with_receipt(
                branch,
                kind,
                response.receipt(""),
            ))
        };
        match response.status {
            429 if response.error_code("/additional_data/rate_limit_reason")
                == "public_api_request_blocked" =>
            {
                terminal("providerRejected", FailureKind::ProviderRejection)
            }
            429 | 529 => retry(FailureKind::RateLimit),
            408 | 500.. => retry(FailureKind::Availability),
            409 => retry(FailureKind::Conflict),
            404 => terminal("notFound", FailureKind::NotFound),
            400 => terminal("providerRejected", FailureKind::Validation),
            401 => terminal("providerRejected", FailureKind::Authentication),
            403 => terminal("providerRejected", FailureKind::Authorization),
            402 | 405..=499 => terminal("providerRejected", FailureKind::ProviderRejection),
            200..=299 => match problem {
                None => Ok(response),
                Some(FailureKind::Transport) => {
                    Err(ReadFailure::retry(FailureKind::Transport, 0.0))
                }
                Some(kind) => terminal("invalidResponse", kind),
            },
            _ => terminal("invalidResponse", FailureKind::Protocol),
        }
    }
}

pub(crate) struct Response {
    status: u16,
    headers: ResponseHeaders,
    pub(crate) body: Vec<u8>,
    request_id: String,
}

impl Response {
    fn new(status: u16, headers: ResponseHeaders, body: Vec<u8>, token: &str) -> Self {
        let mut response = Self {
            status,
            headers,
            body,
            request_id: String::new(),
        };
        response.request_id = response
            .headers
            .get("X-Notion-Request-Id")
            .filter(|value| safe_token(value))
            .map(str::to_owned)
            .unwrap_or_else(|| response.error_code("/request_id"));
        if response.request_id.contains(token) {
            response.request_id.clear();
        }
        response
    }

    pub(crate) fn receipt(&self, id: &str) -> Receipt {
        Receipt {
            provider_request_id: self.request_id.clone(),
            provider_object_id: id.into(),
            ..Receipt::default()
        }
    }

    fn error_code(&self, pointer: &str) -> String {
        serde_json::from_slice::<Value>(&self.body)
            .ok()
            .and_then(|value| {
                value
                    .pointer(pointer)
                    .and_then(Value::as_str)
                    .filter(|value| safe_token(value))
                    .map(str::to_owned)
            })
            .unwrap_or_default()
    }
}

pub(crate) struct ReadFailure {
    branch: Option<&'static str>,
    kind: FailureKind,
    receipt: Box<Receipt>,
    delay: f64,
    message: &'static str,
}

impl ReadFailure {
    pub(crate) fn invalid() -> Self {
        Self::branch("defect", FailureKind::Validation)
    }
    fn auth() -> Self {
        Self::branch("defect", FailureKind::Authentication)
    }

    pub(crate) fn malformed(receipt: Receipt) -> Self {
        Self::with_receipt("invalidResponse", FailureKind::Protocol, receipt)
    }

    fn branch(branch: &'static str, kind: FailureKind) -> Self {
        Self::with_receipt(branch, kind, Receipt::default())
    }

    fn with_receipt(branch: &'static str, kind: FailureKind, receipt: Receipt) -> Self {
        Self {
            branch: Some(branch),
            kind,
            receipt: Box::new(receipt),
            delay: 0.0,
            message: "Notion read could not be completed",
        }
    }

    fn retry(kind: FailureKind, delay: f64) -> Self {
        Self {
            branch: None,
            kind,
            receipt: Box::default(),
            delay,
            message: "Notion read could not be completed",
        }
    }

    pub(crate) fn with_message(mut self, message: &'static str) -> Self {
        self.message = message;
        self
    }

    pub(crate) fn with_object_id(mut self, id: &str) -> Self {
        self.receipt.provider_object_id = id.into();
        self
    }

    pub(crate) fn for_page(mut self, receipt: Receipt) -> Self {
        self.receipt = Box::new(receipt);
        self
    }

    pub(crate) fn attempt<O>(self, operation: &str, value: O) -> QueryAttempt<O> {
        let failure = Failure::new(self.kind, ID, operation, self.message);
        match self.branch {
            Some(branch) => {
                let branch = if operation == "search" && branch == "notFound" {
                    "providerRejected"
                } else {
                    branch
                };
                QueryAttempt::branch(branch, value, *self.receipt, Some(failure))
            }
            None => QueryAttempt::retry(failure, self.delay),
        }
    }
}

fn endpoint(configured: &str) -> Result<String, ValidationError> {
    providerhttp::validate_base_url(if configured.is_empty() {
        API_BASE
    } else {
        configured
    })
}

fn configuration_count(value: &Value) -> Result<usize, ValidationError> {
    value
        .as_u64()
        .and_then(|value| usize::try_from(value).ok())
        .ok_or_else(|| ValidationError::new("invalid Notion limit"))
}

fn safe_token(value: &str) -> bool {
    !value.is_empty() && value.len() <= 128 && value.bytes().all(|byte| byte.is_ascii_graphic())
}

fn reflects_token(body: &[u8], token: &str) -> bool {
    if body
        .windows(token.len())
        .any(|window| window == token.as_bytes())
    {
        return true;
    }
    if !body.contains(&b'\\') {
        return false;
    }
    let Ok(document) = serde_json::from_slice::<Value>(body) else {
        return false;
    };
    let mut pending = vec![&document];
    while let Some(value) = pending.pop() {
        match value {
            Value::String(value) if value.contains(token) => return true,
            Value::Array(values) => pending.extend(values),
            Value::Object(entries) => {
                if entries.keys().any(|name| name.contains(token)) {
                    return true;
                }
                pending.extend(entries.values());
            }
            _ => {}
        }
    }
    false
}

#[cfg(test)]
mod tests {
    use super::reflects_token;

    #[test]
    fn recognizes_a_json_escaped_token() {
        let body = br#"{"value":"\u006etn_test_only"}"#;
        assert!(reflects_token(body, "ntn_test_only"));
        assert!(!reflects_token(body, "ntn_other_test"));
    }
}
