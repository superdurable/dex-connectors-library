// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Credentials,
    credentials::project_credentials,
    requests::{self, GRAPH_ORIGIN, GRAPH_ROOT},
};
use dex_connectors_sdk as sdk;
use percent_encoding::{AsciiSet, NON_ALPHANUMERIC, utf8_percent_encode};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Receipt, Rfc3339NanoTimestamp, ValidationError,
    oauthtoken::ManifestCredentialRefreshDriver,
    projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError},
    providerhttp::{
        self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
        ProviderHttpResponse,
    },
};
use serde_json::Value;
use std::{
    error::Error,
    sync::Arc,
    time::{Duration, SystemTime},
};

pub(crate) const CONNECTOR_ID: &str = "outlook-mail";
pub(crate) const PROVIDER: &str = "microsoft";
const GRAPH_PROVIDER: &str = "microsoft-graph";
const DELEGATED: &str = "microsoft-oauth";
const APP_ONLY: &str = "app-only";
const DEFAULT_LIMIT: usize = 4 * 1024 * 1024;
const REQUEST_TIMEOUT: Duration = Duration::from_secs(20);
const TOKEN_TIMEOUT: Duration = Duration::from_secs(8);
const MAILBOX_ENCODING: &AsciiSet = &NON_ALPHANUMERIC
    .remove(b'@')
    .remove(b'.')
    .remove(b'-')
    .remove(b'_')
    .remove(b'~')
    .remove(b'+')
    .remove(b'=')
    .remove(b':')
    .remove(b'&')
    .remove(b'$');

/// Startup settings for one Outlook Mail connection.
#[derive(Clone, Debug, Default)]
pub struct Config {
    /// App-only mailbox SMTP address, UPN, or Entra object ID. Delegated access uses the connected user's mailbox.
    pub mailbox: String,
    /// Response body bound in bytes. Zero uses the manifest default of 4 MiB.
    pub max_response_bytes: usize,
}

/// An Outlook Mail client resolving current credentials at the start of every operation attempt.
pub struct Client {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    requests: ProviderHttpClient,
    local_origin: Option<String>,
    mailbox: String,
    response_limit: usize,
}

impl Client {
    /// Bind an Outlook Mail connection from the loaded project configuration.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn Error>> {
        let key = ConnectionKey::new(CONNECTOR_ID, connection_name);
        let selected = project
            .connection_configuration(&key)
            .ok_or("Outlook Mail connection is missing")?;
        let method = selected.auth_method_id.as_str();
        if selected.provider != PROVIDER || !matches!(method, DELEGATED | APP_ONLY) {
            return Err("Outlook Mail provider or authorization method differs".into());
        }
        let mut config = Config::default();
        for (name, setting) in selected.configuration.to_json_object()? {
            match name.as_str() {
                "mailbox" if method == APP_ONLY => {
                    config.mailbox = setting
                        .as_str()
                        .ok_or("Invalid Outlook Mail mailbox")?
                        .into();
                }
                "maxResponseBytes" if setting.is_null() || setting.as_str() == Some("") => {}
                "maxResponseBytes" => {
                    config.max_response_bytes = setting
                        .as_u64()
                        .and_then(|value| usize::try_from(value).ok())
                        .ok_or("Invalid Microsoft Graph response limit")?;
                }
                _ => return Err("Unknown Outlook Mail connection setting".into()),
            }
        }
        if method == APP_ONLY && config.mailbox.trim().is_empty() {
            return Err("App-only Outlook Mail requires a mailbox".into());
        }
        let credentials = project_credentials(project, key, method)?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Construct a client with address-checked public HTTPS for Graph and token requests.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::with_http_clients(
            config,
            credentials,
            ProviderHttpClient::new(REQUEST_TIMEOUT, AddressPolicy::PublicHttps)?,
            ProviderHttpClient::new(TOKEN_TIMEOUT, AddressPolicy::PublicHttps)?,
            None,
        )
    }

    /// Supply Graph and token transports, optionally routing Graph requests to a loopback fixture.
    ///
    /// Token endpoints still come from the connection's manifest authorization method.
    pub fn with_http_clients(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        requests: ProviderHttpClient,
        token_requests: ProviderHttpClient,
        local_origin: Option<&str>,
    ) -> Result<Self, ValidationError> {
        let mailbox = config.mailbox.trim().to_owned();
        if !mailbox.is_empty()
            && !is_guid(&mailbox)
            && (!requests::is_bare_address(&mailbox)
                || mailbox.contains(['/', '?', '#', '%', '\'', '\\']))
        {
            return Err(ValidationError::new(
                "Outlook Mail mailbox must be an address or Entra object ID",
            ));
        }
        let authorization: Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Outlook Mail authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Microsoft",
            &authorization,
            token_requests,
            Default::default(),
        )?;
        Ok(Self {
            credentials,
            requests,
            refresh,
            mailbox,
            local_origin: local_origin.map(validate_local_origin).transpose()?,
            response_limit: if config.max_response_bytes == 0 {
                DEFAULT_LIMIT
            } else {
                config.max_response_bytes
            },
        })
    }

    pub(crate) fn open(&self, call: &Call<'_>) -> Result<Session<'_>, Response> {
        let material = match sdk::resolve_credential(self.credentials.as_ref(), call, &self.refresh)
        {
            Ok(credential) => credential,
            Err(error) if terminal_credentials(error.as_ref()) => {
                return Err(Response::failed(
                    Outcome::Rejected,
                    FailureKind::Authentication,
                ));
            }
            Err(_) => return Err(Response::failed(Outcome::Retry, FailureKind::Availability)),
        };
        if !usable(&material) {
            return Err(Response::failed(
                Outcome::Defect,
                FailureKind::Authentication,
            ));
        }
        let root = if material.auth_method == DELEGATED {
            "/me".into()
        } else {
            if self.mailbox.is_empty() {
                return Err(Response::failed(Outcome::Defect, FailureKind::Validation));
            }
            format!(
                "/users/{}",
                utf8_percent_encode(&self.mailbox, MAILBOX_ENCODING)
            )
        };
        Ok(Session {
            client: self,
            material,
            root,
            tried_refresh: false,
        })
    }
}

pub(crate) struct Session<'a> {
    client: &'a Client,
    material: Credentials,
    root: String,
    tried_refresh: bool,
}

impl Session<'_> {
    pub(crate) fn get(
        &mut self,
        call: &Call<'_>,
        path: &str,
        cursor: bool,
        prefers_text: bool,
    ) -> Response {
        self.exchange(call, "GET", path, cursor, prefers_text, None)
    }

    pub(crate) fn write(
        &mut self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        payload: Option<&Value>,
    ) -> Response {
        let encoded = payload.map(Value::to_string);
        self.exchange(
            call,
            method,
            path,
            false,
            false,
            encoded.as_deref().map(str::as_bytes),
        )
    }

    fn exchange(
        &mut self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        cursor: bool,
        prefers_text: bool,
        payload: Option<&[u8]>,
    ) -> Response {
        let graph_target = if cursor {
            format!("{GRAPH_ORIGIN}{path}")
        } else {
            format!("{GRAPH_ROOT}{}{path}", self.root)
        };
        let target = match &self.client.local_origin {
            Some(origin) => format!(
                "{origin}{}",
                graph_target
                    .strip_prefix(GRAPH_ORIGIN)
                    .expect("Graph target")
            ),
            None => graph_target,
        };
        let first = self.send(method, &target, prefers_text, payload);
        if first.status == 401
            && !self.tried_refresh
            && self.client.credentials.supports_refresh_after_rejection()
        {
            self.tried_refresh = true;
            if let Ok(replacement) = sdk::resolve_credential_after_rejection(
                self.client.credentials.as_ref(),
                call,
                &self.client.refresh,
            ) && replacement.auth_method == self.material.auth_method
                && usable(&replacement)
            {
                self.material = replacement;
                return self.send(method, &target, prefers_text, payload);
            }
        }
        first
    }

    fn send(
        &self,
        method: &str,
        target: &str,
        prefers_text: bool,
        payload: Option<&[u8]>,
    ) -> Response {
        let token = self.material.access_token.reveal();
        let preference = if prefers_text {
            "IdType=\"ImmutableId\", outlook.body-content-type=\"text\""
        } else {
            "IdType=\"ImmutableId\""
        };
        let mut request = ProviderHttpRequest::new(method, target)
            .header("Authorization", format!("Bearer {token}"))
            .header("Accept", "application/json")
            .header("Prefer", preference);
        if let Some(payload) = payload {
            request = request
                .header("Content-Type", "application/json")
                .body(payload);
        }
        match self.client.requests.send_traced(&request) {
            Ok(response) => Response::classify(response, token, self.client.response_limit),
            Err(error) => {
                let outcome = if error.is_provably_not_sent() {
                    Outcome::Retry
                } else {
                    Outcome::Ambiguous
                };
                let mut response = Response::failed(outcome, FailureKind::Transport);
                if let ProviderHttpError::Transport(error) = error {
                    response.status = error.status.unwrap_or_default();
                    response.retry_after = providerhttp::parse_retry_after(
                        error.retry_after().unwrap_or_default(),
                        SystemTime::now(),
                    );
                }
                response
            }
        }
    }
}

fn usable(material: &Credentials) -> bool {
    matches!(material.auth_method.as_str(), DELEGATED | APP_ONLY)
        && providerhttp::is_header_safe_credential(material.access_token.reveal())
}

fn validate_local_origin(origin: &str) -> Result<String, ValidationError> {
    let origin = providerhttp::validate_base_url(origin)?;
    let url = url::Url::parse(&origin)
        .map_err(|_| ValidationError::new("Invalid Graph fixture origin"))?;
    let is_loopback = match url.host() {
        Some(url::Host::Ipv4(address)) => address.is_loopback(),
        Some(url::Host::Ipv6(address)) => address.is_loopback(),
        Some(url::Host::Domain("localhost")) => true,
        _ => false,
    };
    if !is_loopback || url.path() != "/" {
        return Err(ValidationError::new(
            "Graph fixture origin must have a loopback host and no path",
        ));
    }
    Ok(origin)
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

fn is_guid(value: &str) -> bool {
    value.len() == 36
        && value.bytes().enumerate().all(|(index, byte)| {
            if matches!(index, 8 | 13 | 18 | 23) {
                byte == b'-'
            } else {
                byte.is_ascii_hexdigit()
            }
        })
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub(crate) enum Outcome {
    Success,
    Retry,
    Ambiguous,
    Rejected,
    Invalid,
    MissingItem,
    Defect,
}

pub(crate) struct Response {
    pub(crate) outcome: Outcome,
    pub(crate) failure: Option<FailureKind>,
    pub(crate) status: u16,
    pub(crate) body: Vec<u8>,
    pub(crate) retry_after: f64,
    request_id: String,
}

impl Response {
    fn failed(outcome: Outcome, failure: FailureKind) -> Self {
        Self {
            outcome,
            failure: Some(failure),
            status: 0,
            body: Vec::new(),
            retry_after: 0.0,
            request_id: String::new(),
        }
    }

    fn classify(mut response: ProviderHttpResponse, token: &str, limit: usize) -> Self {
        let status = response.status();
        let request_id = response
            .headers()
            .get("request-id")
            .filter(|id| {
                (1..=64).contains(&id.len())
                    && !id.contains(token)
                    && id
                        .bytes()
                        .all(|byte| byte.is_ascii_alphanumeric() || byte == b'-')
            })
            .unwrap_or_default()
            .to_owned();
        let retry_after = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or_default(),
            SystemTime::now(),
        );
        if (200..300).contains(&status) {
            let (outcome, failure, body) =
                match providerhttp::read_bounded_body(&mut response, limit) {
                    Ok(body) if !contains_token(&body, token) => (Outcome::Success, None, body),
                    Ok(_) => (Outcome::Invalid, Some(FailureKind::Protocol), Vec::new()),
                    Err(ProviderHttpError::BodyTooLarge(_)) => (
                        Outcome::Invalid,
                        Some(FailureKind::ResponseTooLarge),
                        Vec::new(),
                    ),
                    Err(_) => (Outcome::Ambiguous, Some(FailureKind::Transport), Vec::new()),
                };
            return Self {
                outcome,
                failure,
                status,
                body,
                retry_after: 0.0,
                request_id,
            };
        }
        let body = response
            .read_prefix(providerhttp::MAX_ERROR_BODY_BYTES)
            .unwrap_or_default();
        let code =
            providerhttp::read_error_tokens(&body, &["/error/code", "/error/innerError/code"])
                .into_iter()
                .find(|code| !code.contains(token))
                .unwrap_or_default();
        let (outcome, kind) = failed_status(status, &code);
        Self {
            outcome,
            failure: Some(kind),
            status,
            body: Vec::new(),
            retry_after,
            request_id,
        }
    }

    pub(crate) fn receipt(&self, call: &Call<'_>, object_id: &str) -> Receipt {
        if self.status == 0 {
            return Receipt::default();
        }
        Receipt {
            provider_request_id: self.request_id.clone(),
            ..object_receipt(call, object_id)
        }
    }
}

pub(crate) fn object_receipt(call: &Call<'_>, object_id: &str) -> Receipt {
    Receipt {
        call_id: call.id.clone(),
        provider: GRAPH_PROVIDER.into(),
        observed_at: Rfc3339NanoTimestamp::now_utc(),
        idempotency_key: call.idempotency_key.clone(),
        provider_object_id: object_id.into(),
        ..Receipt::default()
    }
}

fn failed_status(status: u16, code: &str) -> (Outcome, FailureKind) {
    use FailureKind as Kind;
    match status {
        429 | 509 => (Outcome::Retry, Kind::RateLimit),
        408 => (Outcome::Retry, Kind::Availability),
        409 | 423 => (Outcome::Retry, Kind::Conflict),
        501 => (Outcome::Rejected, Kind::ProviderRejection),
        507 => (Outcome::Rejected, Kind::QuotaExhausted),
        500.. => (Outcome::Ambiguous, Kind::Availability),
        401 => (Outcome::Rejected, Kind::Authentication),
        403 if code.contains("Quota") => (Outcome::Rejected, Kind::QuotaExhausted),
        403 => (Outcome::Rejected, Kind::Authorization),
        404 if matches!(code, "" | "ErrorItemNotFound") => (Outcome::MissingItem, Kind::NotFound),
        404 => (Outcome::Rejected, Kind::NotFound),
        400 if code == "ErrorInvalidIdMalformed" => (Outcome::MissingItem, Kind::NotFound),
        300..=399 => (Outcome::Rejected, Kind::Protocol),
        400 | 413 | 422 => (Outcome::Rejected, Kind::Validation),
        _ => (Outcome::Rejected, Kind::ProviderRejection),
    }
}

fn contains_token(body: &[u8], token: &str) -> bool {
    body.windows(token.len())
        .any(|part| part == token.as_bytes())
        || serde_json::from_slice::<Value>(body)
            .ok()
            .is_some_and(|value| reflects(&value, token))
}

fn reflects(value: &Value, token: &str) -> bool {
    match value {
        Value::String(text) => text.contains(token),
        Value::Array(items) => items.iter().any(|item| reflects(item, token)),
        Value::Object(entries) => entries
            .iter()
            .any(|(name, value)| name.contains(token) || reflects(value, token)),
        _ => false,
    }
}

pub(crate) fn failure(operation: &str, kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, GRAPH_PROVIDER, operation, message)
}
