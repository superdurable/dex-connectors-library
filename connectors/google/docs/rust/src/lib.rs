// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Google Docs first-tab text in Dex Steps.
mod credentials;
mod document;
mod generated_definitions;
mod models;
mod render;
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

/// Google Docs deployment settings. Zero limits use the manifest defaults.
pub struct Config {
    /// API root before /v1. Empty selects Google's public endpoint.
    pub docs_endpoint: String,
    /// Successful response size limit in bytes, default 8 MiB.
    pub max_response_bytes: usize,
    /// Rendered UTF-8 text limit, up to 4 MiB, default 1 MiB.
    pub max_text_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            docs_endpoint: "https://docs.googleapis.com".into(),
            max_response_bytes: 8388608,
            max_text_bytes: 1048576,
        }
    }
}

/// Thread-safe Google Docs client. Every Execute resolves the current credentials.
#[derive(Clone)]
pub struct DocsClient {
    connection: Arc<Connection>,
}
struct Connection {
    endpoint: String,
    max_response_bytes: usize,
    max_text_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    http: ProviderHttpClient,
}
impl DocsClient {
    /// Bind Dex Web settings and renewable credentials from the named Google Docs connection.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let entry = project
            .connection_configuration(&sdk::projectconfig::ConnectionKey::new("google-docs", name))
            .ok_or("Google Docs connection is missing")?;
        if entry.provider != "google" {
            return Err("Google Docs provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "docsEndpoint" | "maxResponseBytes" | "maxTextBytes"
                    if value.as_str() == Some("") => {}
                "docsEndpoint" => {
                    config.docs_endpoint =
                        value.as_str().ok_or("invalid Google Docs endpoint")?.into()
                }
                "maxResponseBytes" => {
                    config.max_response_bytes =
                        usize::try_from(value.as_u64().ok_or("invalid Google Docs byte limit")?)?
                }
                "maxTextBytes" => {
                    config.max_text_bytes =
                        usize::try_from(value.as_u64().ok_or("invalid Google Docs text limit")?)?
                }
                "driveEndpoint" => {
                    let endpoint = value.as_str().ok_or("invalid Drive endpoint")?;
                    if !endpoint.is_empty() {
                        validate_base_url(endpoint)?;
                    }
                }
                _ => return Err("unknown Google Docs configuration setting".into()),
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
            .docs_endpoint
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
    /// Supply a transport for both Docs requests and manifest-governed token grants.
    pub fn with_http_client(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let endpoint = validate_base_url(if config.docs_endpoint.is_empty() {
            &defaults.docs_endpoint
        } else {
            &config.docs_endpoint
        })?;
        let text_limit = if config.max_text_bytes == 0 {
            defaults.max_text_bytes
        } else {
            config.max_text_bytes
        };
        if text_limit > 4194304 {
            return Err(ValidationError::new("Google Docs text limit exceeds 4 MiB"));
        }
        let auth = serde_json::from_str(include_str!("generated_refresh_authorization.json"))
            .expect("generated Google Docs authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Google Docs",
            &auth,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            connection: Arc::new(Connection {
                endpoint: format!("{endpoint}/v1/documents"),
                max_text_bytes: text_limit,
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
    /// Bind the first-tab document read operation to the connection.
    pub fn get_document_text(&self) -> GetDocumentTextOperation {
        GetDocumentTextOperation {
            client: self.clone(),
        }
    }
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
        Some(Failure::new(kind, "google-docs", operation, message)),
    )
}
impl Connection {
    fn read(
        &self,
        call: &Call<'_>,
        input: &GetDocumentTextInput,
        format: &str,
    ) -> QueryAttempt<GetDocumentTextOutput> {
        let operation = "getDocumentText";
        let object = input.document_id.as_str();
        let fields = "documentId,title,revisionId,tabs(tabProperties/tabId,childTabs/tabProperties/tabId,documentTab(body,lists))";
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("fields", fields)
            .append_pair("includeTabsContent", "true")
            .append_pair("suggestionsViewMode", "PREVIEW_WITHOUT_SUGGESTIONS")
            .finish();
        let path = format!("/{object}?{query}");
        let initial = match sdk::resolve_credential(&*self.credentials, call, &self.refresh) {
            Ok(keys) if keys.can_read() => keys,
            Err(error)
                if !sdk::is_reauthorization_required(error.as_ref())
                    && !is_terminal_credential_error(error.as_ref()) =>
            {
                return QueryAttempt::retry(
                    Failure::new(
                        FailureKind::Authentication,
                        "google-docs",
                        operation,
                        "connection credentials are temporarily unavailable",
                    ),
                    0.0,
                );
            }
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
                    "google-docs",
                    operation,
                    "Google Docs request could not complete",
                ),
                delay,
            )
        };
        let mut replacement = None;
        for attempt in 0..2 {
            let keys = replacement.as_ref().unwrap_or(&initial);
            let request = ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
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
                provider: "google-docs".into(),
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
                        "tooLarge",
                        operation,
                        FailureKind::ResponseTooLarge,
                        "Google Docs response exceeds the byte limit",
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
                let (branch, output, failure) =
                    models::read_document(&body, format, self.max_text_bytes);
                if serde_json::to_value(&output).is_ok_and(|value| {
                    !contains_secret(&value, &initial) && !contains_secret(&value, keys)
                }) {
                    return QueryAttempt::branch(
                        branch,
                        output,
                        receipt,
                        failure.map(|(kind, reason)| {
                            Failure::new(kind, "google-docs", operation, reason)
                        }),
                    );
                }
                return failed(
                    "invalidResponse",
                    operation,
                    FailureKind::Protocol,
                    "invalid document response",
                    receipt,
                );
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
                "Google Docs rejected the read",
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
/// Reads the first tab without accepting pending suggestions.
pub struct GetDocumentTextOperation {
    client: DocsClient,
}
impl Query for GetDocumentTextOperation {
    type Input = GetDocumentTextInput;
    type Output = GetDocumentTextOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDocumentText::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let format = if input.format.is_empty() {
            "markdown"
        } else {
            input.format.as_str()
        };
        if !document::valid_id(&input.document_id, false)
            || !matches!(format, "markdown" | "plainText")
        {
            return failed(
                "defect",
                "getDocumentText",
                FailureKind::Validation,
                "invalid document ID or format",
                Receipt::default(),
            );
        }
        self.client.connection.read(call, input, format)
    }
}
/// Construct a getDocumentText Step with the selected Google connection, input mapping and branch targets.
pub fn new_get_document_text_step<I>(
    config: QueryStepConfig<I, GetDocumentTextOperation>,
) -> Result<QueryStep<I, GetDocumentTextOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new(
            "Google Docs requires a Google connection",
        ));
    }
    QueryStep::new(config)
}

fn is_terminal_credential_error(error: &(dyn std::error::Error + 'static)) -> bool {
    use sdk::projectconfig::ProjectConfigError;
    error
        .downcast_ref::<ProjectConfigError>()
        .is_some_and(|err| {
            matches!(
                err,
                ProjectConfigError::ConnectionNotSelected
                    | ProjectConfigError::ObjectNotFound
                    | ProjectConfigError::BrokerRejected(_)
            )
        })
}
