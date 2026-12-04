// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Google Forms questionnaires, response pages and individual submissions in Dex Steps.
mod credentials;
mod generated_definitions;
mod models;
mod provider_json;
pub use credentials::{Credentials, project_credentials};
use dex_connectors_sdk as sdk;
pub use models::*;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, parse_retry_after,
    read_bounded_body, validate_base_url,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// Google Forms deployment settings. Zero limits use the manifest defaults.
pub struct Config {
    /// API root before /v1. Empty selects Google's public endpoint.
    pub endpoint: String,
    /// Successful response size limit in bytes, default 1 MiB.
    pub max_response_bytes: usize,
    /// Default list size, from 1 to 1000, default 50.
    pub response_page_size: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: "https://forms.googleapis.com".into(),
            max_response_bytes: 1048576,
            response_page_size: 50,
        }
    }
}

/// Thread-safe Google Forms client. Every Execute resolves the current credentials.
#[derive(Clone)]
pub struct FormsClient {
    connection: Arc<Connection>,
}
struct Connection {
    endpoint: String,
    max_response_bytes: usize,
    response_page_size: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    http: ProviderHttpClient,
}
impl FormsClient {
    /// Bind Dex Web settings and renewable credentials from the named Google Forms connection.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let entry = project
            .connection_configuration(&sdk::projectconfig::ConnectionKey::new(
                "google-forms",
                name,
            ))
            .ok_or("Google Forms connection is missing")?;
        if entry.provider != "google" {
            return Err("Google Forms provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "endpoint" | "maxResponseBytes" | "responsePageSize"
                    if value.as_str() == Some("") => {}
                "endpoint" => {
                    config.endpoint = value
                        .as_str()
                        .ok_or("invalid Google Forms endpoint")?
                        .into()
                }
                "maxResponseBytes" => {
                    config.max_response_bytes =
                        usize::try_from(value.as_u64().ok_or("invalid Google Forms byte limit")?)?
                }
                "responsePageSize" => {
                    config.response_page_size =
                        usize::try_from(value.as_u64().ok_or("invalid Google Forms page size")?)?
                }
                _ => return Err("unknown Google Forms configuration setting".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, name)?),
        )?)
    }
    /// Construct a client with a 25-second redirect-safe HTTP transport.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let policy = if config
            .endpoint
            .get(..7)
            .is_some_and(|v| v.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        Self::with_http_client(
            config,
            credentials,
            ProviderHttpClient::new(Duration::from_secs(25), policy)?,
        )
    }
    /// Supply a transport for both Forms requests and manifest-governed token grants.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let endpoint = validate_base_url(if config.endpoint.is_empty() {
            &defaults.endpoint
        } else {
            &config.endpoint
        })?;
        let page = if config.response_page_size == 0 {
            defaults.response_page_size
        } else {
            config.response_page_size
        };
        if page > 1000 {
            return Err(ValidationError::new("Google Forms page size exceeds 1000"));
        }
        let auth = serde_json::from_str(include_str!("generated_refresh_authorization.json"))
            .expect("generated Google Forms authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Google Forms",
            &auth,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            connection: Arc::new(Connection {
                endpoint: format!("{endpoint}/v1/forms"),
                response_page_size: page,
                max_response_bytes: if config.max_response_bytes == 0 {
                    defaults.max_response_bytes
                } else {
                    config.max_response_bytes
                },
                credentials,
                refresh,
                http,
            }),
        })
    }
    /// Bind the getForm Query to this connection.
    pub fn get_form(&self) -> GetFormOperation {
        GetFormOperation {
            client: self.clone(),
        }
    }
    /// Bind the getResponse Query to this connection.
    pub fn get_response(&self) -> GetResponseOperation {
        GetResponseOperation {
            client: self.clone(),
        }
    }
    /// Bind the listResponses Query to this connection.
    pub fn list_responses(&self) -> ListResponsesOperation {
        ListResponsesOperation {
            client: self.clone(),
        }
    }
}
fn valid_id(id: &str) -> bool {
    !id.is_empty()
        && id.len() <= 256
        && id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
}
fn failed<O: Default>(
    branch: &str,
    operation: &str,
    kind: FailureKind,
    message: &str,
    receipt: Receipt,
) -> QueryAttempt<O> {
    QueryAttempt::branch(
        branch,
        O::default(),
        receipt,
        Some(Failure::new(kind, "google-forms", operation, message)),
    )
}
impl Connection {
    fn read<O: Default + serde::Serialize>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        object: &str,
        branch: &str,
        decode: impl FnOnce(&[u8]) -> Option<O>,
    ) -> QueryAttempt<O> {
        let initial = match sdk::resolve_credential(&*self.credentials, call, &self.refresh) {
            Ok(keys) if keys.can_read() => keys,
            _ => {
                return failed(
                    "defect",
                    operation,
                    FailureKind::Authentication,
                    "Connection credentials are unavailable",
                    Receipt::default(),
                );
            }
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(
                Failure::new(
                    kind,
                    "google-forms",
                    operation,
                    "Google Forms request could not complete",
                ),
                delay,
            )
        };
        let mut replacement = None;
        for attempt in 0..2 {
            let keys = replacement.as_ref().unwrap_or(&initial);
            let request = ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header(
                    "Authorization",
                    format!("Bearer {}", keys.access_token.reveal()),
                );
            let Ok(mut response) = self.http.send_traced(&request) else {
                return retry(FailureKind::Transport, 0.0);
            };
            let status = response.status();
            let headers = response.headers();
            let delay =
                parse_retry_after(headers.get("Retry-After").unwrap_or(""), SystemTime::now());
            let request_id = headers
                .get("X-Goog-Request-Id")
                .filter(|id| !id.is_empty())
                .or_else(|| headers.get("X-Request-Id"))
                .unwrap_or("");
            let mut receipt = Receipt {
                call_id: call.id.clone(),
                idempotency_key: call.idempotency_key.clone(),
                provider: "google-forms".into(),
                provider_request_id: if keys.contains_secret(request_id)
                    || initial.contains_secret(request_id)
                {
                    String::new()
                } else {
                    request_id.into()
                },
                observed_at: Rfc3339NanoTimestamp::now_utc(),
                ..Default::default()
            };
            let success = (200..300).contains(&status);
            let body = match read_bounded_body(
                &mut response,
                self.max_response_bytes
                    .max(sdk::providerhttp::MAX_ERROR_BODY_BYTES),
            ) {
                Ok(body) if !success || body.len() <= self.max_response_bytes => body,
                Err(ProviderHttpError::BodyTooLarge(_)) if !success => Vec::new(),
                Ok(_) | Err(ProviderHttpError::BodyTooLarge(_)) => {
                    return failed(
                        "invalidResponse",
                        operation,
                        FailureKind::ResponseTooLarge,
                        "Google Forms response exceeds the byte limit",
                        receipt,
                    );
                }
                Err(_) => return retry(FailureKind::Transport, 0.0),
            };
            if status == 401
                && attempt == 0
                && self.credentials.supports_refresh_after_rejection()
                && let Ok(fresh) =
                    sdk::resolve_credential_after_rejection(&*self.credentials, call, &self.refresh)
                && fresh.can_read()
            {
                replacement = Some(fresh);
                continue;
            }
            if success {
                if !keys.contains_secret(object) && !initial.contains_secret(object) {
                    receipt.provider_object_id = object.into();
                }
                return match decode(&body) {
                    Some(value)
                        if serde_json::to_value(&value).is_ok_and(|value| {
                            !contains_secret(&value, &initial)
                                && replacement
                                    .as_ref()
                                    .is_none_or(|key| !contains_secret(&value, key))
                        }) =>
                    {
                        QueryAttempt::branch(branch, value, receipt, None)
                    }
                    _ => failed(
                        "invalidResponse",
                        operation,
                        FailureKind::Protocol,
                        "Google Forms returned an invalid resource",
                        receipt,
                    ),
                };
            }
            let rate_limited = status == 429 || status == 403 && is_quota_reason(&body);
            if rate_limited || status == 408 || status >= 500 {
                return retry(
                    if rate_limited {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    delay,
                );
            }
            let kind = match status {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                404 => FailureKind::NotFound,
                409 => FailureKind::Conflict,
                _ => FailureKind::ProviderRejection,
            };
            return failed(
                if status == 404 {
                    "notFound"
                } else {
                    "providerRejected"
                },
                operation,
                kind,
                "Google Forms rejected the read",
                receipt,
            );
        }
        unreachable!("a rejected credential is refreshed at most once")
    }
}
fn contains_secret(value: &serde_json::Value, keys: &Credentials) -> bool {
    match value {
        serde_json::Value::String(s) => keys.contains_secret(s),
        serde_json::Value::Array(items) => items.iter().any(|v| contains_secret(v, keys)),
        serde_json::Value::Object(fields) => fields
            .iter()
            .any(|(k, v)| keys.contains_secret(k) || contains_secret(v, keys)),
        _ => false,
    }
}
fn is_quota_reason(body: &[u8]) -> bool {
    let Ok(error) = serde_json::from_slice::<serde_json::Value>(body) else {
        return false;
    };
    [
        "/error/status",
        "/error/details/0/reason",
        "/error/errors/0/reason",
    ]
    .iter()
    .any(|p| {
        matches!(
            error.pointer(p).and_then(|v| v.as_str()),
            Some("RATE_LIMIT_EXCEEDED" | "rateLimitExceeded" | "userRateLimitExceeded")
        )
    })
}
fn page_query(input: &ListResponsesInput, default_size: usize) -> Option<(String, usize)> {
    if !valid_id(&input.form_id)
        || input.page_token.len() > 4096
        || input.page_token.bytes().any(|b| b <= 32 || b == 127)
        || (!input.submitted_after.is_zero() && !input.submitted_at_or_after.is_zero())
    {
        return None;
    }
    let size = if input.page_size == 0 {
        default_size
    } else {
        usize::try_from(input.page_size).ok()?
    };
    if !(1..=1000).contains(&size) {
        return None;
    }
    let mut params = form_urlencoded::Serializer::new(String::new());
    for (op, time) in [
        (">", &input.submitted_after),
        (">=", &input.submitted_at_or_after),
    ] {
        if !time.is_zero() {
            let utc = time.to_utc();
            if !utc.is_go_encodable() || utc.as_wire_str().starts_with("0000-") {
                return None;
            }
            params.append_pair("filter", &format!("timestamp {op} {}", utc.as_wire_str()));
        }
    }
    params.append_pair("pageSize", &size.to_string());
    if !input.page_token.is_empty() {
        params.append_pair("pageToken", &input.page_token);
    }
    Some((
        format!(
            "/{}/responses?{}",
            input.form_id,
            params.finish().replace("*", "%2A").replace("%7E", "~")
        ),
        size,
    ))
}
/// getForm performs a bounded Google Forms read.
pub struct GetFormOperation {
    client: FormsClient,
}
impl Query for GetFormOperation {
    type Input = GetFormInput;
    type Output = Form;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetForm::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetFormInput) -> QueryAttempt<Form> {
        let invalid = || {
            failed(
                "defect",
                "getForm",
                FailureKind::Validation,
                "Invalid Google Forms input",
                Receipt::default(),
            )
        };
        if !valid_id(&input.form_id) {
            return invalid();
        }
        self.client.connection.read(
            call,
            "getForm",
            &format!("/{}", input.form_id),
            &input.form_id,
            "found",
            |body| provider_json::form(body, &input.form_id),
        )
    }
}
/// Construct a getForm Step with the selected Google connection, input mapping and branch targets.
pub fn new_get_form_step<I>(
    config: QueryStepConfig<I, GetFormOperation>,
) -> Result<QueryStep<I, GetFormOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new(
            "Google Forms requires a Google connection",
        ));
    }
    QueryStep::new(config)
}
/// getResponse performs a bounded Google Forms read.
pub struct GetResponseOperation {
    client: FormsClient,
}
impl Query for GetResponseOperation {
    type Input = GetResponseInput;
    type Output = FormResponse;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetResponse::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetResponseInput) -> QueryAttempt<FormResponse> {
        let invalid = || {
            failed(
                "defect",
                "getResponse",
                FailureKind::Validation,
                "Invalid Google Forms input",
                Receipt::default(),
            )
        };
        if !valid_id(&input.form_id) || !valid_id(&input.response_id) {
            return invalid();
        }
        self.client.connection.read(
            call,
            "getResponse",
            &format!("/{}/responses/{}", input.form_id, input.response_id),
            &input.response_id,
            "found",
            |body| provider_json::response(body, &input.form_id, &input.response_id),
        )
    }
}
/// Construct a getResponse Step with the selected Google connection, input mapping and branch targets.
pub fn new_get_response_step<I>(
    config: QueryStepConfig<I, GetResponseOperation>,
) -> Result<QueryStep<I, GetResponseOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new(
            "Google Forms requires a Google connection",
        ));
    }
    QueryStep::new(config)
}
/// listResponses performs a bounded Google Forms read.
pub struct ListResponsesOperation {
    client: FormsClient,
}
impl Query for ListResponsesOperation {
    type Input = ListResponsesInput;
    type Output = ResponsePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListResponses::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListResponsesInput) -> QueryAttempt<ResponsePage> {
        let invalid = || {
            failed(
                "defect",
                "listResponses",
                FailureKind::Validation,
                "Invalid Google Forms input",
                Receipt::default(),
            )
        };
        let Some((path, size)) = page_query(input, self.client.connection.response_page_size)
        else {
            return invalid();
        };
        self.client.connection.read(
            call,
            "listResponses",
            &path,
            &input.form_id,
            "listed",
            |body| provider_json::page(body, &input.form_id, size),
        )
    }
}
/// Construct a listResponses Step with the selected Google connection, input mapping and branch targets.
pub fn new_list_responses_step<I>(
    config: QueryStepConfig<I, ListResponsesOperation>,
) -> Result<QueryStep<I, ListResponsesOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new(
            "Google Forms requires a Google connection",
        ));
    }
    QueryStep::new(config)
}
