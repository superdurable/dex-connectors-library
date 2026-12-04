// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Credentials, coql::is_field_path, credentials::project_credentials};
use dex_connectors_sdk as sdk;
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Receipt, ValidationError,
    oauthtoken::ManifestCredentialRefreshDriver,
    projectconfig::{ConnectionKey, LoadedProject},
    providerhttp::{
        self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    },
};
use serde_json::Value;
use std::{
    sync::Arc,
    time::{Duration, Instant, SystemTime},
};

pub(crate) const CONNECTOR_ID: &str = "zoho-crm";
pub(crate) const PROVIDER: &str = "zoho";
const DEFAULT_LIMIT: usize = 4_194_304;
const API_TIMEOUT: Duration = Duration::from_secs(10);
const TOKEN_TIMEOUT: Duration = Duration::from_secs(8);
const ATTEMPT_TIMEOUT: Duration = Duration::from_secs(25);

/// Maximum response bytes kept for one Zoho CRM API request.
#[derive(Clone, Copy, Debug)]
pub struct Config {
    /// Body-size limit in bytes. Zero selects the manifest default of 4 MiB.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            max_response_bytes: DEFAULT_LIMIT,
        }
    }
}

/// A Zoho CRM client that resolves credentials at the start of each operation attempt.
pub struct Client {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    requests: ProviderHttpClient,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
    authorization: Value,
    endpoint_override: Option<String>,
    response_limit: usize,
}

impl Client {
    /// Bind a Dex Web connection and its manifest data-center authorization.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new(CONNECTOR_ID, connection_name);
        let selected = project
            .connection_configuration(&key)
            .ok_or("Zoho CRM connection is missing")?;
        if selected.provider != PROVIDER {
            return Err("Zoho CRM connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, setting) in selected.configuration.to_json_object()? {
            match name.as_str() {
                "maxResponseBytes" if setting.is_null() || setting.as_str() == Some("") => {}
                "maxResponseBytes" => {
                    config.max_response_bytes = setting
                        .as_u64()
                        .and_then(|value| usize::try_from(value).ok())
                        .ok_or("Invalid Zoho CRM response limit")?
                }
                _ => return Err("Unknown Zoho CRM connection setting".into()),
            }
        }
        let credentials = project_credentials(project, key, &selected.auth_method_id)?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Construct a client with address-checked HTTPS transport for requests and token exchanges.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::with_http_clients(
            config,
            credentials,
            ProviderHttpClient::new(API_TIMEOUT, AddressPolicy::PublicHttps)?,
            ProviderHttpClient::new(TOKEN_TIMEOUT, AddressPolicy::PublicHttps)?,
            None,
        )
    }

    /// Provide request and token transports. A local fixture can also replace the API root.
    ///
    /// Token refresh always uses the manifest's authorization endpoint for the selected data center.
    pub fn with_http_clients(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        requests: ProviderHttpClient,
        token_requests: ProviderHttpClient,
        local_api_root: Option<&str>,
    ) -> Result<Self, ValidationError> {
        let authorization: Value =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Zoho CRM authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Zoho CRM",
            &authorization,
            token_requests,
            Default::default(),
        )?;
        Ok(Self {
            credentials,
            requests,
            refresh,
            authorization,
            endpoint_override: local_api_root
                .map(providerhttp::validate_base_url)
                .transpose()?,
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
        self.exchange_with_duplicate_retry(call, method, path, body, false)
    }

    pub(crate) fn exchange_with_duplicate_retry(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
        retry_duplicate: bool,
    ) -> Response {
        let deadline = Instant::now() + ATTEMPT_TIMEOUT;
        let mut material =
            match sdk::resolve_credential(self.credentials.as_ref(), call, &self.refresh) {
                Ok(material) => material,
                Err(error) if sdk::is_reauthorization_required(error.as_ref()) => {
                    return Response::failed("providerRejected", FailureKind::Authentication);
                }
                Err(_) => return Response::failed("", FailureKind::Authentication),
            };
        let first = self.exchange_with_material(call, &mut material, deadline, method, path, body);
        if retry_duplicate && first.is_duplicate_record() {
            return self.exchange_with_material(call, &mut material, deadline, method, path, body);
        }
        first
    }

    fn exchange_with_material(
        &self,
        call: &Call<'_>,
        material: &mut Credentials,
        deadline: Instant,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
    ) -> Response {
        let first = self.send(material, deadline, method, path, body);
        if first.status == 401
            && first.error.code != "OAUTH_SCOPE_MISMATCH"
            && self.credentials.supports_refresh_after_rejection()
            && deadline.saturating_duration_since(Instant::now()) > TOKEN_TIMEOUT
            && let Ok(replacement) = sdk::resolve_credential_after_rejection(
                self.credentials.as_ref(),
                call,
                &self.refresh,
            )
            && self.auth_method(&replacement) == self.auth_method(material)
            && self.api_root(&replacement).is_some()
        {
            *material = replacement;
            return self.send(material, deadline, method, path, body);
        }
        first
    }

    fn send(
        &self,
        material: &Credentials,
        deadline: Instant,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
    ) -> Response {
        let Some(root) = self.api_root(material) else {
            return Response::failed("defect", FailureKind::Authentication);
        };
        let token = material.access_token.reveal();
        let mut request = ProviderHttpRequest::new(method, format!("{root}{path}"))
            .header("Accept", "application/json")
            .header("Authorization", format!("Zoho-oauthtoken {token}"));
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        let Ok(mut response) = self.requests.send_traced_before(&request, deadline) else {
            return Response::failed("", FailureKind::Transport);
        };
        let status = response.status();
        let success = (200..300).contains(&status);
        let limit = if success {
            self.response_limit
        } else {
            providerhttp::MAX_ERROR_BODY_BYTES
        };
        let retry_after = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let credits = response
            .headers()
            .get("X-API-CREDITS-REMAINING")
            .unwrap_or("");
        let credits = if (1..=12).contains(&credits.len())
            && credits.bytes().all(|byte| byte.is_ascii_digit())
        {
            credits.into()
        } else {
            String::new()
        };
        let mut body = match providerhttp::read_bounded_body(&mut response, limit) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) if success => {
                return Response::failed("invalidResponse", FailureKind::ResponseTooLarge);
            }
            Err(ProviderHttpError::BodyTooLarge(_)) => Vec::new(),
            Err(_) => return Response::failed("", FailureKind::Transport),
        };
        if contains_token(&body, token) {
            if success {
                return Response::failed("invalidResponse", FailureKind::Protocol);
            }
            body.clear();
        }
        let error = if success {
            ErrorSummary::default()
        } else {
            describe_error(&body)
        };
        let failure = if success {
            None
        } else {
            Some(rejected(status, &error))
        };
        Response {
            status,
            body,
            credits,
            retry_after,
            error,
            failure,
            route: if matches!(status, 408 | 429 | 500..) {
                ""
            } else {
                "providerRejected"
            },
        }
    }

    fn auth_method<'a>(&'a self, credentials: &'a Credentials) -> &'a str {
        if credentials.auth_method.is_empty() {
            self.authorization["defaultMethod"].as_str().unwrap_or("")
        } else {
            &credentials.auth_method
        }
    }

    fn api_root(&self, credentials: &Credentials) -> Option<String> {
        if !providerhttp::is_header_safe_credential(credentials.access_token.reveal()) {
            return None;
        }
        let method_id = self.auth_method(credentials);
        let method = self.authorization["methods"]
            .as_array()?
            .iter()
            .find(|method| method["id"].as_str() == Some(method_id))?;
        let rule = &method["oauth2"]["refresh"]["responseURLValidation"];
        let domain = if credentials.api_domain.is_empty() {
            rule["defaultURL"].as_str()?
        } else {
            &credentials.api_domain
        };
        let root = domain.strip_suffix('/').unwrap_or(domain);
        let host = root.strip_prefix("https://")?;
        if !rule["allowedHosts"]
            .as_array()?
            .iter()
            .any(|allowed| allowed.as_str() == Some(host))
        {
            return None;
        }
        Some(
            self.endpoint_override
                .clone()
                .unwrap_or_else(|| format!("{root}/crm/v8")),
        )
    }
}

pub(crate) struct Response {
    pub(crate) status: u16,
    pub(crate) body: Vec<u8>,
    credits: String,
    pub(crate) retry_after: f64,
    pub(crate) error: ErrorSummary,
    pub(crate) failure: Option<FailureKind>,
    pub(crate) route: &'static str,
}

impl Response {
    fn is_duplicate_record(&self) -> bool {
        if self.failure.is_some() {
            return self.route == "providerRejected" && self.error.code == "DUPLICATE_DATA";
        }
        let Ok(document) = serde_json::from_slice::<Value>(&self.body) else {
            return false;
        };
        matches!(document["data"].as_array().map(Vec::as_slice), Some([record])
            if record["status"] == "error" && record["code"] == "DUPLICATE_DATA")
    }

    fn failed(route: &'static str, failure: FailureKind) -> Self {
        Self {
            status: 0,
            body: Vec::new(),
            credits: String::new(),
            retry_after: 0.0,
            error: ErrorSummary::default(),
            failure: Some(failure),
            route,
        }
    }

    pub(crate) fn receipt(&self, call: &Call<'_>, id: &str) -> Receipt {
        if self.status == 0 {
            return Receipt::default();
        }
        let mut receipt = Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: CONNECTOR_ID.into(),
            provider_object_id: id.to_owned(),
            ..Receipt::default()
        };
        if !self.credits.is_empty() {
            receipt
                .metadata
                .insert("remainingCredits".into(), self.credits.clone());
        }
        receipt
    }
}

#[derive(Default)]
pub(crate) struct ErrorSummary {
    pub(crate) code: String,
    pub(crate) field: String,
    pub(crate) duplicate_record_id: String,
    has_id: bool,
}

impl ErrorSummary {
    pub(crate) fn is_invalid_record_id(&self) -> bool {
        self.code == "INVALID_DATA" && (self.field == "id" || self.field.is_empty() && self.has_id)
    }
}

pub(crate) fn failure(operation: &str, kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, CONNECTOR_ID, operation, message)
}

fn describe_error(body: &[u8]) -> ErrorSummary {
    let Ok(document) = serde_json::from_slice::<Value>(body) else {
        return ErrorSummary::default();
    };
    if let Some(info) = error_object(&document) {
        return info;
    }
    document["data"]
        .as_array()
        .and_then(|data| data.iter().find(|row| row["status"] == "error"))
        .and_then(error_object)
        .unwrap_or_default()
}

pub(crate) fn error_object(value: &Value) -> Option<ErrorSummary> {
    let code = value["code"].as_str()?;
    if code.len() > 64
        || !code.as_bytes().first()?.is_ascii_uppercase()
        || !code
            .bytes()
            .all(|byte| byte.is_ascii_uppercase() || byte.is_ascii_digit() || byte == b'_')
    {
        return None;
    }
    let field = value["details"]["api_name"]
        .as_str()
        .filter(|field| is_field_path(field))
        .unwrap_or("");
    let has_id = !value["details"]["id"].is_null();
    let duplicate_record_id = value["details"]["duplicate_record"]["id"]
        .as_str()
        .filter(|record_id| crate::coql::is_record_id(record_id))
        .unwrap_or_default();
    Some(ErrorSummary {
        code: code.into(),
        field: field.into(),
        duplicate_record_id: duplicate_record_id.into(),
        has_id,
    })
}

pub(crate) fn rejected(status: u16, error: &ErrorSummary) -> FailureKind {
    match status {
        429 => FailureKind::RateLimit,
        408 | 500.. => FailureKind::Availability,
        300..=399 => FailureKind::Protocol,
        _ if error.code == "OAUTH_SCOPE_MISMATCH" => FailureKind::Authorization,
        401 => FailureKind::Authentication,
        403 => FailureKind::Authorization,
        _ if matches!(
            error.code.as_str(),
            "NO_PERMISSION" | "AUTHORIZATION_FAILED"
        ) =>
        {
            FailureKind::Authorization
        }
        _ if error.code == "DUPLICATE_DATA" => FailureKind::Conflict,
        404 => FailureKind::NotFound,
        _ if error.is_invalid_record_id() => FailureKind::NotFound,
        200..=299 | 400 | 422 => FailureKind::Validation,
        _ => FailureKind::ProviderRejection,
    }
}

fn contains_token(body: &[u8], token: &str) -> bool {
    body.windows(token.len())
        .any(|part| part == token.as_bytes())
        || serde_json::from_slice::<Value>(body)
            .ok()
            .is_some_and(|document| reflects(&document, token))
}

fn reflects(value: &Value, token: &str) -> bool {
    match value {
        Value::String(text) => text.contains(token),
        Value::Array(values) => values.iter().any(|value| reflects(value, token)),
        Value::Object(values) => values.values().any(|value| reflects(value, token)),
        _ => false,
    }
}
