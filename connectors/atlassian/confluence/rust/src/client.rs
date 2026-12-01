// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::credentials::{Credentials, project_credentials};
use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError};
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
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
                "pollInterval"
                    if value
                        .as_u64()
                        .is_some_and(|nanos| nanos == 0 || nanos >= 10_000_000_000) => {}
                _ => return Err("Invalid Confluence connection setting".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, connection_name)?),
        )?)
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
                "/oauth/token/accessible-resources",
                deadline,
            )
            .map_err(ReadError::for_site)?;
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
        self.exchange(call, &mut session.credentials, &path, session.deadline)
    }

    fn exchange(
        &self,
        call: &Call<'_>,
        credentials: &mut Credentials,
        path: &str,
        deadline: Instant,
    ) -> Result<Reply, ReadError> {
        let send = |credentials: &Credentials| {
            self.http
                .send_traced_before(
                    &ProviderHttpRequest::new("GET", format!("{}{path}", self.config.endpoint))
                        .header("Accept", "application/json")
                        .header(
                            "Authorization",
                            format!("Bearer {}", credentials.access_token.reveal()),
                        ),
                    deadline,
                )
                .map_err(|_| {
                    ReadError::Retry(FailureKind::Transport, "Confluence request failed", 0.0)
                })
        };
        let mut response = send(credentials)?;
        if response.status() == 401
            && let Ok(replacement) = sdk::resolve_credential_after_rejection(
                self.credentials.as_ref(),
                call,
                &self.refresh,
            )
            && providerhttp::is_header_safe_credential(replacement.access_token.reveal())
        {
            *credentials = replacement;
            response = send(credentials)?;
        }
        let id = response
            .headers()
            .get("Atl-Traceid")
            .filter(|value| {
                (1..=128).contains(&value.len())
                    && value.bytes().all(|b| b.is_ascii_graphic())
                    && !credentials.contains_secret(value)
            })
            .unwrap_or_default()
            .to_owned();
        let document = self.read_response(response, credentials);
        Ok(Reply { document, id })
    }

    fn read_response(
        &self,
        mut response: providerhttp::ProviderHttpResponse,
        credentials: &Credentials,
    ) -> Result<Value, ReadError> {
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or_default(),
            SystemTime::now(),
        );
        match status {
            200..=299 => {}
            429 => {
                return Err(ReadError::Retry(
                    FailureKind::RateLimit,
                    "Confluence rate limited the request",
                    delay,
                ));
            }
            408 | 500.. => {
                return Err(ReadError::Retry(
                    FailureKind::Availability,
                    "Confluence is temporarily unavailable",
                    delay,
                ));
            }
            _ => {
                return Err(if (400..500).contains(&status) {
                    ReadError::Branch(
                        "providerRejected",
                        status_kind(status),
                        "Confluence rejected the request",
                    )
                } else {
                    ReadError::malformed()
                });
            }
        }
        let body = providerhttp::read_bounded_body(&mut response, self.config.max_response_bytes)
            .map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => ReadError::Branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Confluence response exceeds the configured limit",
            ),
            _ => ReadError::Retry(
                FailureKind::Transport,
                "Confluence response was interrupted",
                0.0,
            ),
        })?;
        let text = std::str::from_utf8(&body).map_err(|_| ReadError::malformed())?;
        let document = serde_json::from_str(text).map_err(|_| ReadError::malformed())?;
        if credentials.contains_secret(text) || credentials.is_reflected(&document) {
            return Err(ReadError::malformed());
        }
        Ok(document)
    }
}

pub(crate) struct Session {
    cloud_id: String,
    credentials: Credentials,
    deadline: Instant,
}

pub(crate) struct Reply {
    pub(crate) document: Result<Value, ReadError>,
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

fn status_kind(status: u16) -> FailureKind {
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
