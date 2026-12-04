// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    credentials::{Credentials, project_credentials},
    page_trigger::PollQuota,
};
use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError};
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    ResponseHeaders,
};
use sdk::{Call, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt, ValidationError};
use serde_json::Value;
use std::{
    collections::BTreeSet,
    sync::{Arc, Mutex},
    time::{Duration, Instant, SystemTime},
};

const ENDPOINT: &str = "https://api.atlassian.com";
const MAX_RESPONSE_BYTES: usize = 8 << 20;
const DEFAULT_POLL_INTERVAL: Duration = Duration::from_secs(60);
const TIMEOUT: Duration = Duration::from_secs(20);

/// Confluence gateway and site selection.
pub struct Config {
    /// Absolute HTTPS gateway URL. Blank uses Atlassian's public gateway.
    pub endpoint: String,
    /// Cloud site UUID. Blank selects the sole Confluence site in the OAuth grant.
    pub cloud_id: String,
    /// Maximum response bytes. Zero selects 8 MiB.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: ENDPOINT.into(),
            cloud_id: String::new(),
            max_response_bytes: MAX_RESPONSE_BYTES,
        }
    }
}

/// Confluence Cloud gateway binding. OAuth credentials resolve and refresh per attempt.
pub struct Client {
    config: Config,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    http: ProviderHttpClient,
    discovered_site: Mutex<Option<String>>,
    pub(crate) poll_interval: Duration,
    pub(crate) poll_quota: PollQuota,
}

impl Client {
    /// Bind a gateway, site, and credential source. HTTP is allowed only on loopback.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let endpoint = endpoint(&config.endpoint)?;
        let policy = if endpoint.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        Self::with_http_client(
            config,
            credentials,
            ProviderHttpClient::new(TIMEOUT, policy)?,
        )
    }

    /// Bind an injected transport. The gateway URL and any configured site UUID are still validated.
    pub fn with_http_client(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        config.endpoint = endpoint(&config.endpoint)?;
        config.cloud_id = config.cloud_id.trim().to_ascii_lowercase();
        if !config.cloud_id.is_empty() && !is_cloud_id(&config.cloud_id) {
            return Err(ValidationError::new(
                "Confluence cloudId must be a site UUID",
            ));
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = MAX_RESPONSE_BYTES;
        }
        let declaration =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Confluence authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Confluence",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            config,
            credentials,
            refresh,
            http,
            discovered_site: Mutex::new(None),
            poll_interval: DEFAULT_POLL_INTERVAL,
            poll_quota: PollQuota::default(),
        })
    }

    /// Open a saved Confluence connection and bind its OAuth store.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("confluence", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Confluence connection is missing")?;
        if entry.provider != "atlassian" {
            return Err("Confluence connection provider differs".into());
        }
        let mut config = Config::default();
        let mut poll_interval = DEFAULT_POLL_INTERVAL;
        for (name, value) in entry.configuration.to_json_object()? {
            if value.is_null() || value.as_str() == Some("") {
                continue;
            }
            match name.as_str() {
                "endpoint" => {
                    config.endpoint = value.as_str().ok_or("Invalid Confluence endpoint")?.into()
                }
                "cloudId" => {
                    config.cloud_id = value.as_str().ok_or("Invalid Confluence cloudId")?.into()
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|number| usize::try_from(number).ok())
                        .ok_or("Invalid Confluence response limit")?
                }
                "pollInterval" => match value.as_u64() {
                    Some(0) => {}
                    Some(nanos) if nanos >= 10_000_000_000 => {
                        poll_interval = Duration::from_nanos(nanos)
                    }
                    _ => return Err("Confluence pollInterval must be at least 10s".into()),
                },
                _ => return Err("Invalid Confluence connection setting".into()),
            }
        }
        let mut client = Self::new(
            config,
            Arc::new(project_credentials(project, connection_name)?),
        )?;
        client.poll_interval = poll_interval;
        Ok(client)
    }

    pub(crate) fn start_session(&self, call: &Call<'_>) -> Result<Session, ReadError> {
        let deadline = Instant::now() + Duration::from_secs(25);
        let mut credentials =
            sdk::resolve_credential(self.credentials.as_ref(), call, &self.refresh).map_err(
                |error| {
                    if sdk::is_reauthorization_required(error.as_ref())
                        || matches!(
                            error.downcast_ref::<ProjectConfigError>(),
                            Some(
                                ProjectConfigError::ObjectNotFound
                                    | ProjectConfigError::Invalid(_)
                                    | ProjectConfigError::ConnectionNotSelected
                                    | ProjectConfigError::BrokerRejected(_)
                            )
                        )
                    {
                        ReadError::Branch(
                            "defect",
                            FailureKind::Authentication,
                            "Confluence authorization is unavailable",
                        )
                    } else {
                        ReadError::Retry(
                            FailureKind::Availability,
                            "Confluence credentials could not be read",
                            0.0,
                        )
                    }
                },
            )?;
        if !providerhttp::is_header_safe_credential(credentials.access_token.reveal()) {
            return Err(ReadError::Branch(
                "defect",
                FailureKind::Authentication,
                "Confluence access token is invalid",
            ));
        }
        let cloud_id = self.resolve_site(call, &mut credentials, deadline)?;
        Ok(Session {
            cloud_id,
            credentials,
            deadline,
        })
    }

    pub(crate) fn needs_site_lookup(&self) -> bool {
        self.config.cloud_id.is_empty()
            && self
                .discovered_site
                .lock()
                .unwrap_or_else(|error| error.into_inner())
                .is_none()
    }

    fn resolve_site(
        &self,
        call: &Call<'_>,
        credentials: &mut Credentials,
        deadline: Instant,
    ) -> Result<String, ReadError> {
        if !self.config.cloud_id.is_empty() {
            return Ok(self.config.cloud_id.clone());
        }
        let mut cached = self
            .discovered_site
            .lock()
            .unwrap_or_else(|error| error.into_inner());
        if let Some(site) = cached.as_ref() {
            return Ok(site.clone());
        }
        let reply = self
            .exchange(
                call,
                credentials,
                Request {
                    method: "GET",
                    path: "/oauth/token/accessible-resources",
                    body: None,
                    deadline,
                },
            )
            .map(Response::read)
            .map_err(|_| ReadError::transport())?;
        let response = reply.document.map_err(ReadError::for_site)?;
        let document = response
            .as_array()
            .ok_or_else(|| ReadError::malformed().for_site())?;
        let choices: BTreeSet<_> = document
            .iter()
            .filter(|site| {
                site["scopes"].as_array().is_some_and(|scopes| {
                    scopes.iter().any(|scope| {
                        scope
                            .as_str()
                            .is_some_and(|scope| scope.contains("confluence"))
                    })
                })
            })
            .filter_map(|site| {
                site["id"]
                    .as_str()
                    .filter(|id| is_cloud_id(id))
                    .map(str::to_ascii_lowercase)
            })
            .collect();
        let unique = match choices.len() {
            0 => {
                return Err(ReadError::Branch(
                    "defect",
                    FailureKind::Authorization,
                    "The grant covers no Confluence sites",
                ));
            }
            1 => choices.into_iter().next().unwrap(),
            _ => {
                return Err(ReadError::Branch(
                    "defect",
                    FailureKind::Validation,
                    "Choose the Confluence cloudId for this connection",
                ));
            }
        };
        *cached = Some(unique.clone());
        Ok(unique)
    }

    pub(crate) fn get(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        path: &str,
    ) -> Result<Reply, ReadError> {
        let path = format!("/ex/confluence/{}{}", session.cloud_id, path);
        self.exchange(
            call,
            &mut session.credentials,
            Request {
                method: "GET",
                path: &path,
                body: None,
                deadline: session.deadline,
            },
        )
        .map(Response::read)
        .map_err(|_| ReadError::transport())
    }

    pub(crate) fn write(
        &self,
        call: &Call<'_>,
        session: &mut Session,
        method: &'static str,
        path: &str,
        body: &[u8],
        deadline: Option<Instant>,
    ) -> WriteOutcome {
        let path = format!("/ex/confluence/{}{}", session.cloud_id, path);
        match self.exchange(
            call,
            &mut session.credentials,
            Request {
                method,
                path: &path,
                body: Some(body),
                deadline: deadline
                    .map_or(session.deadline, |deadline| deadline.min(session.deadline)),
            },
        ) {
            Ok(response) => response.write(),
            Err(error) if error.is_provably_not_sent() => {
                WriteOutcome::NotApplied(FailureKind::Transport, 0.0)
            }
            Err(_) => WriteOutcome::Ambiguous(FailureKind::Transport, 0.0),
        }
    }

    fn exchange(
        &self,
        call: &Call<'_>,
        credentials: &mut Credentials,
        request: Request<'_>,
    ) -> Result<Response, ProviderHttpError> {
        let send = |credentials: &Credentials| {
            let mut outbound = ProviderHttpRequest::new(
                request.method,
                format!("{}{}", self.config.endpoint, request.path),
            )
            .header("Accept", "application/json")
            .header(
                "Authorization",
                format!("Bearer {}", credentials.access_token.reveal()),
            );
            if let Some(body) = request.body {
                outbound = outbound
                    .header("Content-Type", "application/json")
                    .body(body);
            }
            self.http.send_traced_before(&outbound, request.deadline)
        };
        let mut response = match send(credentials) {
            Ok(response) => response,
            Err(error) => return Response::from_exchange_error(error, credentials),
        };
        if response.status() == 401
            && let Ok(replacement) = sdk::resolve_credential_after_rejection(
                self.credentials.as_ref(),
                call,
                &self.refresh,
            )
            && providerhttp::is_header_safe_credential(replacement.access_token.reveal())
        {
            *credentials = replacement;
            response = match send(credentials) {
                Ok(response) => response,
                Err(error) => return Response::from_exchange_error(error, credentials),
            };
        }
        let status = response.status();
        let (id, delay) = response_metadata(response.headers(), credentials);
        let limit = if (200..=299).contains(&status) {
            self.config.max_response_bytes
        } else {
            providerhttp::MAX_ERROR_BODY_BYTES
        };
        let body = providerhttp::read_bounded_body(&mut response, limit)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => FailureKind::ResponseTooLarge,
                _ => FailureKind::Transport,
            })
            .and_then(|body| {
                let text = std::str::from_utf8(&body).map_err(|_| FailureKind::Protocol)?;
                let document = serde_json::from_str::<Value>(text).ok();
                if credentials.contains_secret(text)
                    || document
                        .as_ref()
                        .is_some_and(|value| credentials.is_reflected(value))
                {
                    return Err(FailureKind::Protocol);
                }
                Ok(document)
            });
        Ok(Response {
            status,
            delay,
            body,
            id,
        })
    }
}

struct Request<'a> {
    method: &'static str,
    path: &'a str,
    body: Option<&'a [u8]>,
    deadline: Instant,
}

struct Response {
    status: u16,
    delay: f64,
    body: Result<Option<Value>, FailureKind>,
    id: String,
}

impl Response {
    fn from_exchange_error(
        error: ProviderHttpError,
        credentials: &Credentials,
    ) -> Result<Self, ProviderHttpError> {
        let (status, headers, kind) = match &error {
            ProviderHttpError::Transport(error) => {
                (error.status, error.headers.as_ref(), FailureKind::Transport)
            }
            ProviderHttpError::BodyTooLarge(error) => (
                Some(error.status),
                Some(&error.headers),
                FailureKind::ResponseTooLarge,
            ),
            _ => return Err(error),
        };
        let Some(status) = status else {
            return Err(error);
        };
        let (id, delay) = headers
            .map(|headers| response_metadata(headers, credentials))
            .unwrap_or_default();
        Ok(Self {
            status,
            delay,
            body: Err(kind),
            id,
        })
    }

    fn read(self) -> Reply {
        let document = match self.status {
            200..=299 => match self.body {
                Ok(Some(body)) => Ok(body),
                Ok(None) | Err(FailureKind::Protocol) => Err(ReadError::malformed()),
                Err(FailureKind::Transport) => Err(ReadError::transport()),
                Err(kind) => Err(ReadError::Branch(
                    "invalidResponse",
                    kind,
                    "Confluence response exceeds the configured limit",
                )),
            },
            429 => Err(ReadError::Retry(
                FailureKind::RateLimit,
                "Confluence rate limited the request",
                self.delay,
            )),
            408 | 500.. => Err(ReadError::Retry(
                FailureKind::Availability,
                "Confluence is temporarily unavailable",
                self.delay,
            )),
            400..=499 => Err(ReadError::Branch(
                "providerRejected",
                status_kind(self.status),
                "Confluence rejected the request",
            )),
            _ => Err(ReadError::malformed()),
        };
        Reply {
            document,
            id: self.id,
            status: self.status,
        }
    }

    fn write(self) -> WriteOutcome {
        match self.status {
            200..=299 => WriteOutcome::Accepted(
                self.body.and_then(|body| body.ok_or(FailureKind::Protocol)),
                Receipt {
                    provider_request_id: self.id,
                    ..Receipt::default()
                },
            ),
            429 => WriteOutcome::NotApplied(FailureKind::RateLimit, self.delay),
            503 => WriteOutcome::NotApplied(FailureKind::Availability, self.delay),
            _ if matches!(
                self.body,
                Err(FailureKind::Transport | FailureKind::ResponseTooLarge)
            ) =>
            {
                WriteOutcome::Ambiguous(FailureKind::Transport, 0.0)
            }
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422 => WriteOutcome::Refused(
                self.status,
                Receipt {
                    provider_request_id: self.id,
                    ..Receipt::default()
                },
            ),
            _ => WriteOutcome::Ambiguous(FailureKind::Availability, self.delay),
        }
    }
}

pub(crate) enum WriteOutcome {
    Accepted(Result<Value, FailureKind>, Receipt),
    NotApplied(FailureKind, f64),
    Refused(u16, Receipt),
    Ambiguous(FailureKind, f64),
}

pub(crate) struct Session {
    pub(crate) cloud_id: String,
    credentials: Credentials,
    deadline: Instant,
}

pub(crate) struct Reply {
    pub(crate) document: Result<Value, ReadError>,
    pub(crate) status: u16,
    id: String,
}

impl Reply {
    pub(crate) fn receipt(&self) -> Receipt {
        Receipt {
            provider_request_id: self.id.clone(),
            ..Receipt::default()
        }
    }
}

pub(crate) enum ReadError {
    Branch(&'static str, FailureKind, &'static str),
    Retry(FailureKind, &'static str, f64),
}

impl ReadError {
    fn transport() -> Self {
        Self::Retry(
            FailureKind::Transport,
            "Confluence response was interrupted",
            0.0,
        )
    }

    pub(crate) fn malformed() -> Self {
        Self::Branch(
            "invalidResponse",
            FailureKind::Protocol,
            "Confluence returned an unusable response",
        )
    }

    fn for_site(self) -> Self {
        match self {
            Self::Branch(_, FailureKind::ResponseTooLarge, message) => {
                Self::Branch("defect", FailureKind::Protocol, message)
            }
            Self::Branch(_, kind, message) => Self::Branch("defect", kind, message),
            retry => retry,
        }
    }

    pub(crate) fn attempt<T>(
        self,
        operation: &str,
        output: T,
        receipt: Receipt,
    ) -> QueryAttempt<T> {
        let failure = |kind, message| Failure::new(kind, "confluence", operation, message);
        match self {
            Self::Branch(branch, kind, message) => {
                QueryAttempt::branch(branch, output, receipt, Some(failure(kind, message)))
            }
            Self::Retry(kind, message, delay) => QueryAttempt::retry(failure(kind, message), delay),
        }
    }
}

fn response_metadata(headers: &ResponseHeaders, credentials: &Credentials) -> (String, f64) {
    let id = headers
        .get("Atl-Traceid")
        .filter(|value| {
            (1..=128).contains(&value.len())
                && value.bytes().all(|byte| byte.is_ascii_graphic())
                && !credentials.contains_secret(value)
        })
        .unwrap_or_default()
        .to_owned();
    let delay = providerhttp::parse_retry_after(
        headers.get("Retry-After").unwrap_or_default(),
        SystemTime::now(),
    );
    (id, delay)
}

fn endpoint(value: &str) -> Result<String, ValidationError> {
    let value = if value.is_empty() { ENDPOINT } else { value };
    if value.contains('\\') {
        return Err(ValidationError::new("Invalid Confluence endpoint"));
    }
    providerhttp::validate_base_url(value)
}

fn is_cloud_id(value: &str) -> bool {
    value.len() == 36
        && value.bytes().enumerate().all(|(index, byte)| {
            if matches!(index, 8 | 13 | 18 | 23) {
                byte == b'-'
            } else {
                byte.is_ascii_hexdigit()
            }
        })
}

pub(crate) fn status_kind(status: u16) -> FailureKind {
    match status {
        400 => FailureKind::Validation,
        401 => FailureKind::Authentication,
        403 => FailureKind::Authorization,
        404 => FailureKind::NotFound,
        409 => FailureKind::Conflict,
        _ => FailureKind::ProviderRejection,
    }
}

#[cfg(test)]
#[path = "client_test.rs"]
mod tests;
