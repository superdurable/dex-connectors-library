// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, credentials::project_credentials};
use dex_connectors_sdk::{
    Call, CredentialProvider, Failure, FailureKind, MutationAttempt, QueryAttempt, Receipt,
    ValidationError,
    oauthtoken::ManifestCredentialRefreshDriver,
    projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError},
    providerhttp::{
        self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
        ProviderHttpResponse, ResponseHeaders,
    },
};
use serde_json::Value;
use std::{
    collections::{BTreeMap, HashSet},
    error::Error,
    sync::Arc,
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};

pub(crate) const ID: &str = "github";
const BASE: &str = "https://api.github.com";
const API_VERSION: &str = "2026-03-10";
const TIMEOUT: Duration = Duration::from_secs(15);

/// Connection settings for GitHub REST operations. Empty strings and zero values use manifest defaults.
#[derive(Clone, Debug, Default)]
pub struct Config {
    /// GitHub Enterprise REST API base URL. Empty uses GitHub.com.
    pub base_url: String,
    /// API version in YYYY-MM-DD form.
    pub api_version: String,
    /// Timeout for a single request.
    pub timeout: Duration,
    /// Maximum bytes retained for one provider response.
    pub max_response_bytes: usize,
    /// Public repositories returned when a query omits its limit.
    pub default_repository_limit: usize,
    /// Hard cap for public repositories, at most 500.
    pub max_repositories: usize,
    /// Characters kept in a pull request description.
    pub max_pull_request_body_characters: usize,
    /// Characters kept in a changed-file patch.
    pub max_patch_characters: usize,
    /// Characters kept in a commit message.
    pub max_commit_message_characters: usize,
}

/// GitHub REST client with a named credential source and bounded responses.
pub struct Client {
    pub(crate) endpoint: String,
    version: String,
    requests: ProviderHttpClient,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    now: fn() -> SystemTime,
    limit: usize,
    pub(crate) default_repositories: usize,
    pub(crate) max_repositories: usize,
    pub(crate) max_pull_request_body_characters: usize,
    pub(crate) max_patch_characters: usize,
    pub(crate) max_commit_message_characters: usize,
}

impl Client {
    /// Resolve a named GitHub connection, including its authorization method and saved settings.
    pub fn from_project(project: &LoadedProject, name: &str) -> Result<Self, Box<dyn Error>> {
        let key = ConnectionKey::new(ID, name);
        let selected = project
            .connection_configuration(&key)
            .ok_or("GitHub connection is missing")?;
        if selected.provider != ID
            || !matches!(
                selected.auth_method_id.as_str(),
                "" | "github-oauth" | "github-oauth-repository" | "github-oauth-projects"
            )
        {
            return Err("GitHub connection identity differs".into());
        }
        let mut config = Config::default();
        for (name, value) in selected.configuration.to_json_object()? {
            if value.is_null() || value.as_str() == Some("") {
                continue;
            }
            match name.as_str() {
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("Invalid GitHub base URL")?.into()
                }
                "apiVersion" => {
                    config.api_version = value.as_str().ok_or("Invalid GitHub API version")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_u64()
                            .filter(|nanos| *nanos <= i64::MAX as u64)
                            .ok_or("Invalid GitHub request timeout")?,
                    )
                }
                "maxResponseBytes" => config.max_response_bytes = config_integer(&value)?,
                "defaultRepositoryLimit" => {
                    config.default_repository_limit = config_integer(&value)?
                }
                "maxRepositories" => config.max_repositories = config_integer(&value)?,
                "maxPullRequestBodyCharacters" => {
                    config.max_pull_request_body_characters = config_integer(&value)?
                }
                "maxPatchCharacters" => config.max_patch_characters = config_integer(&value)?,
                "maxCommitMessageCharacters" => {
                    config.max_commit_message_characters = config_integer(&value)?
                }
                _ => return Err("Unexpected GitHub connection setting".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, key, &selected.auth_method_id)?),
        )?)
    }

    /// Use public HTTPS for GitHub and token refresh, allowing loopback HTTP for development.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let timeout = if config.timeout.is_zero() {
            TIMEOUT
        } else {
            config.timeout
        };
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::LoopbackOnly
        } else {
            AddressPolicy::PublicHttps
        };
        Self::with_http_clients(
            config,
            credentials,
            ProviderHttpClient::new(timeout, policy)?,
            ProviderHttpClient::new(TIMEOUT, AddressPolicy::PublicHttps)?,
            SystemTime::now,
        )
    }

    /// Inject API and token transports and the wall clock used for GitHub rate-limit delays.
    pub fn with_http_clients(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        requests: ProviderHttpClient,
        tokens: ProviderHttpClient,
        now: fn() -> SystemTime,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(if config.base_url.is_empty() {
            BASE
        } else {
            &config.base_url
        })?;
        let version = if config.api_version.is_empty() {
            API_VERSION.into()
        } else {
            config.api_version
        };
        if version.len() != 10
            || !version.bytes().enumerate().all(|(index, byte)| {
                if matches!(index, 4 | 7) {
                    byte == b'-'
                } else {
                    byte.is_ascii_digit()
                }
            })
        {
            return Err(ValidationError::new(
                "GitHub API version must use YYYY-MM-DD",
            ));
        }
        let max_repositories = or_default(config.max_repositories, 500);
        let default_repositories = or_default(config.default_repository_limit, 100);
        if max_repositories > 500 || default_repositories > max_repositories {
            return Err(ValidationError::new("GitHub repository limits are invalid"));
        }
        let authorization: Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated GitHub authorization");
        Ok(Self {
            endpoint,
            version,
            requests,
            credentials,
            now,
            refresh: ManifestCredentialRefreshDriver::new(
                "GitHub",
                &authorization,
                tokens,
                Default::default(),
            )?,
            limit: or_default(config.max_response_bytes, 2 << 20),
            max_repositories,
            default_repositories,
            max_pull_request_body_characters: or_default(
                config.max_pull_request_body_characters,
                4000,
            ),
            max_patch_characters: or_default(config.max_patch_characters, 4000),
            max_commit_message_characters: or_default(config.max_commit_message_characters, 4000),
        })
    }

    pub(crate) fn resolve(&self, call: &Call<'_>) -> Result<Credentials, RequestFailure> {
        self.resolve_for_mutation(call)
            .map_err(|_| RequestFailure::missing_authorization())
    }

    pub(crate) fn resolve_for_mutation(
        &self,
        call: &Call<'_>,
    ) -> Result<Credentials, RequestFailure> {
        let material =
            dex_connectors_sdk::resolve_credential(self.credentials.as_ref(), call, &self.refresh)
                .map_err(|error| {
                    if is_terminal_credential_error(error.as_ref()) {
                        RequestFailure::missing_authorization()
                    } else {
                        RequestFailure::retry(FailureKind::Authentication, 0.0)
                    }
                })?;
        if !providerhttp::is_header_safe_credential(material.access_token.reveal()) {
            return Err(RequestFailure::missing_authorization());
        }
        Ok(material)
    }

    pub(crate) fn get(
        &self,
        call: &Call<'_>,
        keys: &mut Credentials,
        path: &str,
        query: impl IntoIterator<Item = (&'static str, String)>,
    ) -> Result<Response, RequestFailure> {
        let query = query.into_iter().collect::<BTreeMap<_, _>>();
        let mut target = format!("{}{path}", self.endpoint);
        if !query.is_empty() {
            let query = form_urlencoded::Serializer::new(String::new())
                .extend_pairs(query)
                .finish();
            target.push('?');
            target.push_str(&query);
        }
        self.send_repeatable_request(call, keys, "GET", &target, None)
    }

    pub(crate) fn send_repeatable_request(
        &self,
        call: &Call<'_>,
        keys: &mut Credentials,
        method: &str,
        target: &str,
        payload: Option<&[u8]>,
    ) -> Result<Response, RequestFailure> {
        let first = self.send(keys, method, target, payload)?;
        if first.status == 401
            && let Some(replacement) = self.replacement_credential(call, keys)
        {
            *keys = replacement;
            return self.send(keys, method, target, payload);
        }
        Ok(first)
    }

    pub(crate) fn replacement_credential(
        &self,
        call: &Call<'_>,
        current: &Credentials,
    ) -> Option<Credentials> {
        if !self.credentials.supports_refresh_after_rejection() {
            return None;
        }
        let replacement = dex_connectors_sdk::resolve_credential_after_rejection(
            self.credentials.as_ref(),
            call,
            &self.refresh,
        )
        .ok()?;
        (replacement.auth_method == current.auth_method
            && providerhttp::is_header_safe_credential(replacement.access_token.reveal()))
        .then_some(replacement)
    }

    pub(crate) fn send_creation(
        &self,
        keys: &Credentials,
        path: &str,
        payload: &[u8],
        deadline: Instant,
    ) -> Result<(Response, bool), ProviderHttpError> {
        let request = self.request(
            keys,
            "POST",
            &format!("{}{path}", self.endpoint),
            Some(payload),
        );
        match self.requests.send_traced_before(&request, deadline) {
            Ok(provider) => {
                let (response, body_failure) =
                    self.capture_response(keys, provider, FailureKind::Transport);
                Ok((response, body_failure.is_none()))
            }
            Err(ProviderHttpError::Transport(error)) if error.status.is_some() => Ok((
                Response::new(
                    error.status.unwrap_or_default(),
                    error.headers.unwrap_or_default(),
                    keys,
                ),
                false,
            )),
            Err(error) => Err(error),
        }
    }

    fn send(
        &self,
        keys: &Credentials,
        method: &str,
        target: &str,
        payload: Option<&[u8]>,
    ) -> Result<Response, RequestFailure> {
        let request = self.request(keys, method, target, payload);
        let transport_failure = if payload.is_some() {
            FailureKind::Transport
        } else {
            FailureKind::Availability
        };
        let provider = self
            .requests
            .send_traced(&request)
            .map_err(|_| RequestFailure::retry(transport_failure, 0.0))?;
        let (response, failure) = self.capture_response(keys, provider, transport_failure);
        match failure {
            Some(FailureKind::ResponseTooLarge) => Err(RequestFailure::branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                response.receipt(),
            )),
            Some(FailureKind::Protocol) => Err(RequestFailure::malformed(response.receipt())),
            Some(kind) => Err(RequestFailure::retry(kind, 0.0)),
            None => Ok(response),
        }
    }

    fn request(
        &self,
        keys: &Credentials,
        method: &str,
        target: &str,
        payload: Option<&[u8]>,
    ) -> ProviderHttpRequest {
        let mut request = ProviderHttpRequest::new(method, target)
            .header("Accept", "application/vnd.github+json")
            .header(
                "Authorization",
                format!("Bearer {}", keys.access_token.reveal()),
            )
            .header("User-Agent", "superdurable-dex-github-connector/0.1")
            .header("X-Github-Api-Version", &self.version);
        if let Some(payload) = payload {
            request = request
                .header("Content-Type", "application/json")
                .body(payload);
        }
        request
    }

    fn capture_response(
        &self,
        keys: &Credentials,
        mut provider: ProviderHttpResponse,
        transport_failure: FailureKind,
    ) -> (Response, Option<FailureKind>) {
        let mut response = Response::new(provider.status(), provider.headers().clone(), keys);
        let body = match providerhttp::read_bounded_body(&mut provider, self.limit) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return (response, Some(FailureKind::ResponseTooLarge));
            }
            Err(_) => return (response, Some(transport_failure)),
        };
        if (200..300).contains(&response.status)
            && (keys.reflects(&String::from_utf8_lossy(&body))
                || serde_json::from_slice(&body).is_ok_and(|value| reflects(&value, keys)))
        {
            return (response, Some(FailureKind::Protocol));
        }
        response.body = body;
        (response, None)
    }

    pub(crate) fn classify(
        &self,
        response: &Response,
        receipt: Receipt,
    ) -> Result<(), RequestFailure> {
        let remaining = response.header("X-RateLimit-Remaining") == "0";
        let after = response.header("Retry-After");
        if response.status == 429
            || response.status == 403
                && (remaining
                    || !after.is_empty()
                    || serde_json::from_slice::<Value>(&response.body).is_ok_and(|value| {
                        value["message"]
                            .as_str()
                            .is_some_and(|message| message.to_lowercase().contains("rate limit"))
                    }))
        {
            let reset = if remaining {
                response.header("X-RateLimit-Reset").parse::<u64>().ok()
            } else {
                None
            };
            let now = (self.now)()
                .duration_since(UNIX_EPOCH)
                .unwrap_or_default()
                .as_secs_f64();
            let delay = after
                .parse::<u64>()
                .ok()
                .filter(|seconds| *seconds > 0)
                .map(|seconds| seconds as f64)
                .or_else(|| {
                    reset
                        .map(|epoch| epoch as f64 - now)
                        .filter(|delay| *delay > 0.0)
                })
                .unwrap_or(60.0);
            return Err(RequestFailure::retry(FailureKind::RateLimit, delay));
        }
        match response.status {
            200..=299 => Ok(()),
            401 => Err(RequestFailure::branch(
                "authorizationRevoked",
                FailureKind::Authentication,
                receipt,
            )),
            403 => Err(RequestFailure::branch(
                "insufficientScope",
                FailureKind::Authorization,
                receipt,
            )),
            404 => Err(RequestFailure::branch(
                "notFound",
                FailureKind::NotFound,
                receipt,
            )),
            500.. => Err(RequestFailure::retry(FailureKind::Availability, 0.0)),
            _ => Err(RequestFailure::branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                receipt,
            )),
        }
    }
}

pub(crate) struct Response {
    pub(crate) status: u16,
    pub(crate) body: Vec<u8>,
    headers: ResponseHeaders,
    request_id: String,
}

impl Response {
    fn new(status: u16, headers: ResponseHeaders, keys: &Credentials) -> Self {
        let request_id = ["X-GitHub-Request-Id", "X-Request-Id"]
            .iter()
            .filter_map(|name| headers.get(name))
            .map(str::trim)
            .find(|value| {
                !value.is_empty()
                    && value.len() <= 128
                    && !keys.reflects(value)
                    && value
                        .bytes()
                        .all(|byte| byte.is_ascii_alphanumeric() || b"-_.:/".contains(&byte))
            })
            .unwrap_or_default()
            .to_owned();
        Self {
            status,
            headers,
            request_id,
            body: Vec::new(),
        }
    }

    pub(crate) fn header(&self, name: &str) -> &str {
        self.headers.get(name).unwrap_or_default()
    }
    pub(crate) fn link_headers(&self) -> impl Iterator<Item = &str> {
        self.headers
            .entries()
            .iter()
            .filter(|(name, _)| name.eq_ignore_ascii_case("Link"))
            .map(|(_, value)| value.as_str())
    }

    pub(crate) fn receipt(&self) -> Receipt {
        Receipt {
            provider_request_id: self.request_id.clone(),
            ..Receipt::default()
        }
    }

    pub(crate) fn public_scopes(&self, receipt: Receipt) -> Result<(), RequestFailure> {
        self.require_scopes(&["read:user", "user:email"], receipt)
    }

    pub(crate) fn issue_scopes(
        &self,
        auth_method: &str,
        receipt: Receipt,
    ) -> Result<(), RequestFailure> {
        match auth_method {
            "" | "github-oauth" => self.public_scopes(receipt),
            "github-oauth-repository" => self.require_scopes(&["repo"], receipt),
            "github-oauth-projects" => self.require_scopes(&["project", "repo"], receipt),
            _ => Err(RequestFailure::branch(
                "insufficientScope",
                FailureKind::Authorization,
                receipt,
            )),
        }
    }

    fn require_scopes(&self, expected: &[&str], receipt: Receipt) -> Result<(), RequestFailure> {
        let scopes: HashSet<&str> = self
            .header("X-OAuth-Scopes")
            .split(',')
            .map(str::trim)
            .filter(|value| !value.is_empty())
            .collect();
        if scopes.len() != expected.len() || !expected.iter().all(|scope| scopes.contains(scope)) {
            return Err(RequestFailure::branch(
                "insufficientScope",
                FailureKind::Authorization,
                receipt,
            ));
        }
        Ok(())
    }
}

pub(crate) struct RequestFailure {
    pub(crate) branch: Option<&'static str>,
    pub(crate) kind: FailureKind,
    pub(crate) receipt: Box<Receipt>,
    pub(crate) delay: f64,
}

impl RequestFailure {
    pub(crate) fn branch(branch: &'static str, kind: FailureKind, receipt: Receipt) -> Self {
        Self {
            branch: Some(branch),
            kind,
            receipt: Box::new(receipt),
            delay: 0.0,
        }
    }

    fn missing_authorization() -> Self {
        Self::branch("defect", FailureKind::Authentication, Receipt::default())
    }

    pub(crate) fn retry(kind: FailureKind, delay: f64) -> Self {
        Self {
            branch: None,
            kind,
            receipt: Box::default(),
            delay,
        }
    }

    pub(crate) fn malformed(receipt: Receipt) -> Self {
        Self::branch("invalidResponse", FailureKind::Protocol, receipt)
    }

    pub(crate) fn attempt<O: Default>(self, operation: &str) -> QueryAttempt<O> {
        let failure = Failure::new(self.kind, ID, operation, "GitHub request did not complete");
        match self.branch {
            Some(branch) => {
                QueryAttempt::branch(branch, O::default(), *self.receipt, Some(failure))
            }
            None => QueryAttempt::retry(failure, self.delay),
        }
    }

    pub(crate) fn after_absolute_write_status(mut self, status: u16) -> Self {
        if !matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) {
            self.branch = None;
        } else if self.branch == Some("providerRejected") && matches!(status, 400 | 422) {
            self.kind = FailureKind::Validation;
        }
        self
    }

    pub(crate) fn retry_after_unknown_write(mut self) -> Self {
        self.branch = None;
        self
    }

    pub(crate) fn mutation<O>(self, operation: &str, requested: O) -> MutationAttempt<O> {
        let failure = Failure::new(
            self.kind,
            ID,
            operation,
            "GitHub issue write did not complete",
        );
        match self.branch {
            Some(branch) => {
                MutationAttempt::branch(branch, requested, *self.receipt, Some(failure))
            }
            None => MutationAttempt::retry(failure, self.delay),
        }
    }
}

fn is_terminal_credential_error(error: &(dyn Error + 'static)) -> bool {
    dex_connectors_sdk::is_reauthorization_required(error)
        || std::iter::successors(Some(error), |error| (*error).source())
            .take(32)
            .any(|cause| {
                matches!(
                    cause.downcast_ref::<ProjectConfigError>(),
                    Some(
                        ProjectConfigError::ObjectNotFound
                            | ProjectConfigError::ConnectionNotSelected
                            | ProjectConfigError::BrokerRejected(_)
                            | ProjectConfigError::ConnectionNotInFile(_)
                            | ProjectConfigError::Invalid(_)
                    )
                )
            })
}

fn reflects(value: &Value, keys: &Credentials) -> bool {
    let mut pending = vec![value];
    while let Some(value) = pending.pop() {
        match value {
            Value::String(text) if keys.reflects(text) => return true,
            Value::Array(items) => pending.extend(items),
            Value::Object(entries) => {
                if entries.keys().any(|key| keys.reflects(key)) {
                    return true;
                }
                pending.extend(entries.values());
            }
            _ => {}
        }
    }
    false
}

fn or_default(value: usize, default: usize) -> usize {
    if value == 0 { default } else { value }
}

fn config_integer(value: &Value) -> Result<usize, Box<dyn Error>> {
    value
        .as_u64()
        .and_then(|number| usize::try_from(number).ok())
        .ok_or_else(|| "Invalid GitHub numerical setting".into())
}
