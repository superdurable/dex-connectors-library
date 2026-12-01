// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, credentials::project_credentials};
use dex_connectors_sdk as sdk;
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Receipt, Rfc3339NanoTimestamp, ValidationError,
    oauthtoken::ManifestCredentialRefreshDriver,
    projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError},
    providerhttp::{
        self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    },
};
use serde_json::Value;
use std::{error::Error, sync::Arc, time::Duration};

pub(crate) const ID: &str = "google-calendar";
pub(crate) const PROVIDER: &str = "google";
const API_ENDPOINT: &str = "https://www.googleapis.com/calendar/v3";
const DEFAULT_LIMIT: usize = 4 * 1024 * 1024;
const HTTP_TIMEOUT: Duration = Duration::from_secs(25);

/// Connection-level Google Calendar settings.
#[derive(Clone, Debug, Default)]
pub struct Config {
    /// Absolute HTTPS API base for an explicitly supported compatible gateway. Empty uses Calendar v3.
    pub endpoint: String,
    /// Complete response body limit in bytes. Zero uses the manifest default.
    pub max_response_bytes: usize,
}

/// A Google Calendar client that resolves current credentials before an operation.
pub struct Client {
    endpoint: String,
    response_limit: usize,
    requests: ProviderHttpClient,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
}

impl Client {
    /// Bind the named connection and its credentials from a loaded project.
    pub fn from_project(project: &LoadedProject, name: &str) -> Result<Self, Box<dyn Error>> {
        let key = ConnectionKey::new(ID, name);
        let selected = project
            .connection_configuration(&key)
            .ok_or("Google Calendar connection is missing")?;
        if selected.provider != PROVIDER
            || !matches!(
                selected.auth_method_id.as_str(),
                "" | "google-oauth" | "workspace-domain-delegation"
            )
        {
            return Err("Google Calendar provider or authorization method differs".into());
        }
        let mut config = Config::default();
        for (name, value) in selected.configuration.to_json_object()? {
            match name.as_str() {
                "endpoint" if value.is_null() => {}
                "endpoint" => {
                    config.endpoint = value
                        .as_str()
                        .ok_or("Invalid Google Calendar endpoint")?
                        .into()
                }
                "maxResponseBytes" if value.is_null() || value.as_str() == Some("") => {}
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|bytes| usize::try_from(bytes).ok())
                        .ok_or("Invalid Google Calendar response limit")?
                }
                "pollInterval" => {} // Used by the eventChanged Trigger.
                _ => return Err("Unknown Google Calendar setting".into()),
            }
        }
        let credentials = project_credentials(project, key, &selected.auth_method_id)?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Construct a client with address-checked public HTTPS for requests and token exchanges.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::with_http_clients(
            config,
            credentials,
            ProviderHttpClient::new(HTTP_TIMEOUT, AddressPolicy::PublicHttps)?,
            ProviderHttpClient::new(HTTP_TIMEOUT, AddressPolicy::PublicHttps)?,
        )
    }

    /// Supply API and credential transports. A fixture can use a loopback HTTP endpoint.
    pub fn with_http_clients(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        requests: ProviderHttpClient,
        tokens: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = if config.endpoint.is_empty() {
            API_ENDPOINT.into()
        } else {
            providerhttp::validate_base_url(&config.endpoint)?
        };
        let address = url::Url::parse(&endpoint)
            .map_err(|_| ValidationError::new("Invalid Google Calendar endpoint"))?;
        if address.scheme() != "https"
            && !matches!(address.host_str(), Some("127.0.0.1" | "localhost"))
        {
            return Err(ValidationError::new(
                "Google Calendar endpoint must use HTTPS",
            ));
        }
        let authorization: Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("Generated Google Calendar authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Google",
            &authorization,
            tokens,
            Default::default(),
        )?;
        Ok(Self {
            endpoint,
            requests,
            credentials,
            refresh,
            response_limit: if config.max_response_bytes == 0 {
                DEFAULT_LIMIT
            } else {
                config.max_response_bytes
            },
        })
    }

    pub(crate) fn exchange(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
    ) -> Response {
        match self.session(call) {
            Ok(mut session) => session.request(call, method, path, body, ""),
            Err(response) => response,
        }
        .with_availability_for_transport()
    }

    pub(crate) fn session(&self, call: &Call<'_>) -> Result<Session<'_>, Response> {
        let material = match sdk::resolve_credential(self.credentials.as_ref(), call, &self.refresh)
        {
            Ok(material) if material.can_read() => material,
            Ok(_) => return Err(Response::failed("defect", FailureKind::Authentication)),
            Err(error) if terminal_credentials(error.as_ref()) => {
                return Err(Response::failed("defect", FailureKind::Authentication));
            }
            Err(_) => return Err(Response::failed("", FailureKind::Authentication)),
        };
        Ok(Session {
            client: self,
            material,
        })
    }

    fn send(
        &self,
        material: &Credentials,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
        etag: &str,
    ) -> Response {
        let mut request = ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
            .header(
                "Authorization",
                format!("Bearer {}", material.access_token.reveal()),
            )
            .header("Accept", "application/json");
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        if !etag.is_empty() {
            request = request.header("If-Match", etag);
        }
        let Ok(mut response) = self.requests.send_traced(&request) else {
            return Response::failed("", FailureKind::Transport);
        };
        let status = response.status();
        let request_id = ["X-Goog-Request-Id", "X-Request-Id"]
            .into_iter()
            .filter_map(|name| response.headers().get(name))
            .find(|id| {
                !id.is_empty()
                    && id.len() <= 128
                    && !material.contains_secret(id)
                    && id.bytes().all(|character| character.is_ascii_graphic())
            })
            .unwrap_or_default()
            .to_owned();
        let retry_after = response
            .headers()
            .get("Retry-After")
            .unwrap_or_default()
            .to_owned();
        let content = match providerhttp::read_bounded_body(&mut response, self.response_limit) {
            Ok(content) => content,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return Response {
                    status,
                    request_id,
                    ..Response::failed("invalidResponse", FailureKind::ResponseTooLarge)
                };
            }
            Err(_) => return Response::failed("", FailureKind::Transport),
        };
        if contains_secret(&content, material) {
            return Response {
                status,
                request_id,
                ..Response::failed("invalidResponse", FailureKind::Protocol)
            };
        }
        if (200..300).contains(&status) {
            return Response {
                status,
                request_id,
                body: content,
                failure: None,
                branch: "",
                retry_after: 0.0,
            };
        }
        let (branch, kind, delay) = classify(status, &reason(&content), &retry_after);
        Response {
            status,
            request_id,
            retry_after: delay,
            ..Response::failed(branch, kind)
        }
    }
}

pub(crate) struct Session<'a> {
    client: &'a Client,
    material: Credentials,
}

impl Session<'_> {
    pub(crate) fn request(
        &mut self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
        etag: &str,
    ) -> Response {
        let first = self.client.send(&self.material, method, path, body, etag);
        if first.status == 401
            && first.branch != "invalidResponse"
            && self.client.credentials.supports_refresh_after_rejection()
            && let Ok(updated) = sdk::resolve_credential_after_rejection(
                self.client.credentials.as_ref(),
                call,
                &self.client.refresh,
            )
            && updated.can_read()
            && sdk::oauthtoken::ManifestCredential::auth_method_id(&updated)
                == sdk::oauthtoken::ManifestCredential::auth_method_id(&self.material)
        {
            self.material = updated;
            return self.client.send(&self.material, method, path, body, etag);
        }
        first
    }
}

fn terminal_credentials(mut error: &(dyn Error + 'static)) -> bool {
    if sdk::is_reauthorization_required(error) {
        return true;
    }
    loop {
        if matches!(
            error.downcast_ref::<ProjectConfigError>(),
            Some(
                ProjectConfigError::ObjectNotFound
                    | ProjectConfigError::ConnectionNotSelected
                    | ProjectConfigError::BrokerRejected(_)
            )
        ) {
            return true;
        }
        let Some(source) = error.source() else {
            return false;
        };
        error = source;
    }
}

fn contains_secret(raw: &[u8], material: &Credentials) -> bool {
    if material.contains_secret(&String::from_utf8_lossy(raw)) {
        return true;
    }
    serde_json::from_slice::<Value>(raw)
        .ok()
        .is_some_and(|value| reflects(&value, material))
}

fn reflects(value: &Value, material: &Credentials) -> bool {
    match value {
        Value::String(text) => material.contains_secret(text),
        Value::Array(items) => items.iter().any(|item| reflects(item, material)),
        Value::Object(fields) => fields
            .iter()
            .any(|(name, value)| material.contains_secret(name) || reflects(value, material)),
        _ => false,
    }
}

fn reason(body: &[u8]) -> String {
    serde_json::from_slice::<Value>(body)
        .ok()
        .and_then(|document| {
            document["error"]["errors"]
                .as_array()?
                .iter()
                .filter_map(|detail| detail["reason"].as_str())
                .find(|reason| {
                    matches!(
                        *reason,
                        "rateLimitExceeded"
                            | "userRateLimitExceeded"
                            | "quotaExceeded"
                            | "dailyLimitExceeded"
                    )
                })
                .map(str::to_owned)
        })
        .unwrap_or_default()
}

fn classify(status: u16, reason: &str, retry: &str) -> (&'static str, FailureKind, f64) {
    use FailureKind as Kind;
    let retry_kind = match status {
        429 => Kind::RateLimit,
        403 if matches!(reason, "rateLimitExceeded" | "userRateLimitExceeded") => Kind::RateLimit,
        408 | 500.. => Kind::Availability,
        _ if matches!(reason, "quotaExceeded" | "dailyLimitExceeded") => {
            return ("providerRejected", Kind::QuotaExhausted, 0.0);
        }
        400 => return ("providerRejected", Kind::Validation, 0.0),
        401 => return ("providerRejected", Kind::Authentication, 0.0),
        403 => return ("providerRejected", Kind::Authorization, 0.0),
        404 => return ("providerRejected", Kind::NotFound, 0.0),
        411 | 413 | 414 | 415 | 422 => return ("providerRejected", Kind::ProviderRejection, 0.0),
        _ => Kind::Availability,
    };
    if retry.is_empty() {
        ("", retry_kind, 0.0)
    } else if let Ok(seconds) = retry.parse::<i64>()
        && seconds >= 0
    {
        ("", retry_kind, seconds as f64)
    } else {
        ("", Kind::Protocol, 0.0)
    }
}

pub(crate) struct Response {
    pub(crate) status: u16,
    pub(crate) body: Vec<u8>,
    pub(crate) failure: Option<FailureKind>,
    pub(crate) branch: &'static str,
    pub(crate) retry_after: f64,
    request_id: String,
}

impl Response {
    pub(crate) fn with_availability_for_transport(mut self) -> Self {
        if self.failure == Some(FailureKind::Transport) {
            self.failure = Some(FailureKind::Availability);
        }
        self
    }

    fn failed(branch: &'static str, failure: FailureKind) -> Self {
        Self {
            status: 0,
            body: Vec::new(),
            failure: Some(failure),
            branch,
            retry_after: 0.0,
            request_id: String::new(),
        }
    }

    pub(crate) fn receipt(&self, call: &Call<'_>, object_id: &str) -> Receipt {
        if self.status == 0 {
            return Receipt::default();
        }
        Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: ID.into(),
            provider_object_id: object_id.into(),
            provider_request_id: self.request_id.clone(),
            observed_at: Rfc3339NanoTimestamp::now_utc(),
            ..Receipt::default()
        }
    }
}

pub(crate) fn failure(operation: &str, kind: FailureKind, detail: &str) -> Failure {
    Failure::new(kind, ID, operation, detail)
}
