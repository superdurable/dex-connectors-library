// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    Call, CredentialProvider, Failure, FailureKind, MutationAttempt, QueryAttempt, Receipt,
    SecretString, ValidationError, is_reauthorization_required,
    projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError, ProjectCredentialProvider},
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
pub(crate) const READ_TIMEOUT: Duration = Duration::from_secs(20);
const READ_DEADLINE: Duration = Duration::from_secs(25);
const WRITE_TIMEOUT: Duration = Duration::from_secs(60);
const WRITE_DEADLINE: Duration = Duration::from_secs(85);
const CREATE_DEADLINE: Duration = Duration::from_secs(115);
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
    pub(crate) poll_interval: Duration,
    pub(crate) poll_page_size: usize,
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
        let http = ProviderHttpClient::new(WRITE_TIMEOUT, policy)?;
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
            poll_interval: if config.poll_interval.is_zero() {
                Duration::from_secs(30)
            } else {
                config.poll_interval
            },
            poll_page_size: if config.poll_page_size == 0 {
                100
            } else {
                config.poll_page_size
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

    pub(crate) fn open(&self, call: &Call<'_>) -> Result<ProviderSession<'_>, OperationFailure> {
        self.start_session(call, READ_DEADLINE, false)
    }

    pub(crate) fn open_write(
        &self,
        call: &Call<'_>,
    ) -> Result<ProviderSession<'_>, OperationFailure> {
        self.start_session(call, WRITE_DEADLINE, true)
    }

    pub(crate) fn open_create(
        &self,
        call: &Call<'_>,
    ) -> Result<ProviderSession<'_>, OperationFailure> {
        self.start_session(call, CREATE_DEADLINE, true)
    }

    fn start_session(
        &self,
        call: &Call<'_>,
        timeout: Duration,
        retry_credential_failure: bool,
    ) -> Result<ProviderSession<'_>, OperationFailure> {
        let credentials = self.credentials.resolve(call).map_err(|error| {
            let terminal = is_reauthorization_required(&*error)
                || matches!(
                    error.downcast_ref::<ProjectConfigError>(),
                    Some(
                        ProjectConfigError::ObjectNotFound
                            | ProjectConfigError::ConnectionNotSelected
                            | ProjectConfigError::ConnectionNotInFile(_)
                            | ProjectConfigError::BrokerRejected(_)
                    )
                );
            if retry_credential_failure && !terminal {
                OperationFailure::retry(FailureKind::Authentication, 0.0)
            } else {
                OperationFailure::auth()
            }
        })?;
        if !providerhttp::is_header_safe_credential(credentials.api_token.reveal()) {
            return Err(OperationFailure::auth());
        }
        Ok(ProviderSession {
            client: self,
            credentials,
            deadline: Instant::now() + timeout,
        })
    }
}

pub(crate) struct ProviderSession<'a> {
    client: &'a Client,
    credentials: Credentials,
    deadline: Instant,
}

impl ProviderSession<'_> {
    pub(crate) fn exchange(
        &self,
        method: &str,
        path: &str,
        query: impl IntoIterator<Item = (&'static str, String)>,
        body: Option<Value>,
    ) -> Result<Response, OperationFailure> {
        let (response, problem) = self.send(method, path, query, body, READ_TIMEOUT)?;
        self.classify_read(response, problem)
    }

    pub(crate) fn update_properties(
        &self,
        page_id: &str,
        payload: Value,
    ) -> Result<Response, OperationFailure> {
        let (response, problem) = self.send(
            "PATCH",
            &format!("/pages/{page_id}"),
            [],
            Some(payload),
            WRITE_TIMEOUT,
        )?;
        self.classify_repeatable_write(response, problem)
            .map_err(|failure| failure.with_object_id(page_id))
    }

    pub(crate) fn send(
        &self,
        method: &str,
        path: &str,
        query: impl IntoIterator<Item = (&'static str, String)>,
        body: Option<Value>,
        timeout: Duration,
    ) -> Result<(Response, Option<FailureKind>), OperationFailure> {
        let request = self.request(method, path, query, body)?;
        self.send_request(&request, self.deadline.min(Instant::now() + timeout))
            .map_err(|_| OperationFailure::retry(FailureKind::Transport, 0.0))
    }

    pub(crate) fn create_request(
        &self,
        body: Value,
    ) -> Result<ProviderHttpRequest, OperationFailure> {
        self.request("POST", "/pages", [], Some(body))
    }

    pub(crate) fn send_create(
        &self,
        request: &ProviderHttpRequest,
        deadline: Instant,
    ) -> Result<(Response, Option<FailureKind>), ProviderHttpError> {
        self.send_request(
            request,
            self.deadline
                .min(deadline)
                .min(Instant::now() + WRITE_TIMEOUT),
        )
    }

    fn request(
        &self,
        method: &str,
        path: &str,
        query: impl IntoIterator<Item = (&'static str, String)>,
        body: Option<Value>,
    ) -> Result<ProviderHttpRequest, OperationFailure> {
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
                    .map_err(|_| OperationFailure::branch("defect", FailureKind::LocalDefect))?,
            );
        }
        Ok(request)
    }

    fn send_request(
        &self,
        request: &ProviderHttpRequest,
        deadline: Instant,
    ) -> Result<(Response, Option<FailureKind>), ProviderHttpError> {
        let token = self.credentials.api_token.reveal();
        let mut incoming = match self.client.http.send_traced_before(request, deadline) {
            Ok(incoming) => incoming,
            Err(ProviderHttpError::Transport(error)) if error.status.is_some() => {
                let response = Response::new(
                    error.status.unwrap_or_default(),
                    error.headers.unwrap_or_default(),
                    Vec::new(),
                    token,
                );
                return Ok((response, Some(FailureKind::Transport)));
            }
            Err(error) => return Err(error),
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
        Ok((Response::new(status, headers, body, token), problem))
    }

    pub(crate) fn classify_read(
        &self,
        response: Response,
        problem: Option<FailureKind>,
    ) -> Result<Response, OperationFailure> {
        let retry = |kind| Err(OperationFailure::retry(kind, self.retry_delay(&response)));
        let terminal = |branch, kind| {
            Err(OperationFailure::with_receipt(
                branch,
                kind,
                response.receipt(""),
            ))
        };
        match response.status {
            429 if response.is_blocked_rate_limit() => {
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
                    Err(OperationFailure::retry(FailureKind::Transport, 0.0))
                }
                Some(kind) => terminal("invalidResponse", kind),
            },
            _ => terminal("invalidResponse", FailureKind::Protocol),
        }
    }

    fn classify_repeatable_write(
        &self,
        response: Response,
        problem: Option<FailureKind>,
    ) -> Result<Response, OperationFailure> {
        let status = response.status;
        if (200..300).contains(&status) {
            return match problem {
                Some(kind) => Err(OperationFailure::retry(kind, 0.0)),
                None => Ok(response),
            };
        }
        let delay = self.retry_delay(&response);
        let (branch, kind) = match (status, problem) {
            (_, Some(FailureKind::Transport | FailureKind::ResponseTooLarge)) => {
                return Err(OperationFailure::retry(FailureKind::Transport, delay));
            }
            (429, _) if response.is_blocked_rate_limit() => {
                ("providerRejected", FailureKind::ProviderRejection)
            }
            (429 | 529, _) => return Err(OperationFailure::retry(FailureKind::RateLimit, delay)),
            (409, _) => return Err(OperationFailure::retry(FailureKind::Conflict, delay)),
            _ => match response.write_refusal() {
                Some(refusal) => refusal,
                None => return Err(OperationFailure::retry(FailureKind::Availability, delay)),
            },
        };
        Err(OperationFailure::with_receipt(
            branch,
            kind,
            response.receipt(""),
        ))
    }

    pub(crate) fn retry_delay(&self, response: &Response) -> f64 {
        providerhttp::parse_retry_after(
            response.headers.get("Retry-After").unwrap_or_default(),
            (self.client.now)(),
        )
    }
}

pub(crate) struct Response {
    pub(crate) status: u16,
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

    pub(crate) fn write_refusal(&self) -> Option<(&'static str, FailureKind)> {
        match self.status {
            404 => Some(("notFound", FailureKind::NotFound)),
            400 => Some(("providerRejected", FailureKind::Validation)),
            401 => Some(("providerRejected", FailureKind::Authentication)),
            403 => Some(("providerRejected", FailureKind::Authorization)),
            411 | 413..=415 | 422 => Some(("providerRejected", FailureKind::ProviderRejection)),
            429 if self.is_blocked_rate_limit() => {
                Some(("providerRejected", FailureKind::ProviderRejection))
            }
            _ => None,
        }
    }

    fn is_blocked_rate_limit(&self) -> bool {
        self.status == 429
            && self.error_code("/additional_data/rate_limit_reason") == "public_api_request_blocked"
    }

    pub(crate) fn error_code(&self, pointer: &str) -> String {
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

pub(crate) struct OperationFailure {
    branch: Option<&'static str>,
    kind: FailureKind,
    receipt: Box<Receipt>,
    delay: f64,
    message: &'static str,
}

impl OperationFailure {
    pub(crate) fn invalid() -> Self {
        Self::branch("defect", FailureKind::Validation)
    }
    fn auth() -> Self {
        Self::branch("defect", FailureKind::Authentication)
    }

    pub(crate) fn malformed(receipt: Receipt) -> Self {
        Self::with_receipt("invalidResponse", FailureKind::Protocol, receipt)
    }

    pub(crate) fn branch(branch: &'static str, kind: FailureKind) -> Self {
        Self::with_receipt(branch, kind, Receipt::default())
    }

    pub(crate) fn with_receipt(branch: &'static str, kind: FailureKind, receipt: Receipt) -> Self {
        Self {
            branch: Some(branch),
            kind,
            receipt: Box::new(receipt),
            delay: 0.0,
            message: "Notion request could not be completed",
        }
    }

    pub(crate) fn retry(kind: FailureKind, delay: f64) -> Self {
        Self {
            branch: None,
            kind,
            receipt: Box::default(),
            delay,
            message: "Notion request could not be completed",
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

    pub(crate) fn retry_after(&self, kind: FailureKind) -> Option<f64> {
        (self.is_retry() && self.kind == kind).then_some(self.delay)
    }

    pub(crate) fn is_retry(&self) -> bool {
        self.branch.is_none()
    }

    pub(crate) fn uncertain<O>(self, operation: &str, value: O) -> MutationAttempt<O> {
        let failure = Failure::new(self.kind, ID, operation, self.message);
        MutationAttempt::uncertain(value, failure, *self.receipt)
    }

    pub(crate) fn mutation<O>(self, operation: &str, value: O) -> MutationAttempt<O> {
        let failure = Failure::new(self.kind, ID, operation, self.message);
        match self.branch {
            Some(branch) => MutationAttempt::branch(branch, value, *self.receipt, Some(failure)),
            None => MutationAttempt::retry(failure, self.delay),
        }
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
