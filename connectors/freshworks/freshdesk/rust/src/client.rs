// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk as sdk;
use sdk::projectconfig::{
    ConnectionKey, LoadedProject, ProjectConfigError, ProjectCredentialProvider,
};
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    ResponseHeaders,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt, SecretString,
    ValidationError,
};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// The private Freshdesk agent API key resolved for each call.
pub type Credentials = SecretString;

/// Freshdesk helpdesk API settings.
pub struct Config {
    /// The lowercase subdomain before .freshdesk.com.
    pub domain: String,
    /// Maximum bytes in a provider response. Zero selects 4 MiB.
    pub max_response_bytes: usize,
}

/// Freshdesk API binding with bounded, redirect-safe requests and per-call credentials.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}

const TIMEOUT: Duration = Duration::from_secs(12);

impl Client {
    /// Load the helpdesk domain, response limit, and credential source from a Dex project connection.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("freshdesk", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Freshdesk connection is missing")?;
        if entry.provider != "freshdesk" {
            return Err("Freshdesk connection provider differs".into());
        }
        let settings = entry.configuration.to_json_object()?;
        let domain = settings
            .get("domain")
            .and_then(serde_json::Value::as_str)
            .ok_or("Freshdesk domain is required")?;
        let max_response_bytes = match settings.get("maxResponseBytes") {
            None | Some(serde_json::Value::Null) => 0,
            Some(value) if value.as_str() == Some("") => 0,
            Some(value) => value
                .as_u64()
                .and_then(|value| usize::try_from(value).ok())
                .ok_or("invalid Freshdesk response limit")?,
        };
        let provider = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .map(SecretString::new)
                    .ok_or_else(|| "Freshdesk API key is unavailable".into())
            }),
            None,
        )?;
        Ok(Self::new(
            Config {
                domain: domain.into(),
                max_response_bytes,
            },
            Arc::new(provider),
        )?)
    }

    /// Construct a client for the given Freshdesk account and credential source.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        if !valid_domain(&config.domain) {
            return Err(ValidationError::new(
                "Freshdesk domain must be a lowercase helpdesk subdomain",
            ));
        }
        let endpoint = format!("https://{}.freshdesk.com/api/v2", config.domain);
        Self::with_http_client(
            &endpoint,
            config.max_response_bytes,
            credentials,
            ProviderHttpClient::new(TIMEOUT, AddressPolicy::PublicHttps)?,
        )
    }

    /// Supply a transport and endpoint for a Freshdesk-compatible test instance.
    pub fn with_http_client(
        endpoint: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(endpoint)?;
        if endpoint.contains('\\') {
            return Err(ValidationError::new("Invalid Freshdesk endpoint"));
        }
        let target = url::Url::parse(&endpoint)
            .map_err(|_| ValidationError::new("Invalid Freshdesk endpoint"))?;
        let is_test_host = matches!(target.host(), Some(url::Host::Domain("localhost")))
            || target.host_str().is_some_and(|host| {
                host.trim_matches(['[', ']'])
                    .parse::<std::net::IpAddr>()
                    .is_ok_and(|address| address.is_loopback())
            });
        let is_provider = target.scheme() == "https"
            && target
                .host_str()
                .and_then(|host| host.strip_suffix(".freshdesk.com"))
                .is_some_and(valid_domain);
        if !is_test_host && !is_provider {
            return Err(ValidationError::new(
                "Freshdesk API host must be a helpdesk subdomain or a loopback test host",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes: if max_response_bytes == 0 {
                4 << 20
            } else {
                max_response_bytes
            },
            credentials,
            http,
        })
    }

    pub(crate) fn resolve(&self, call: &Call<'_>) -> Result<SecretString, RequestError> {
        let defect = || {
            RequestError::Branch(
                "defect",
                FailureKind::Authentication,
                "Freshdesk connection credentials are unavailable",
            )
        };
        let key = self.credentials.resolve(call).map_err(|error| {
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
                defect()
            } else {
                RequestError::Retry(
                    FailureKind::Availability,
                    "Freshdesk credentials could not be read",
                    0.0,
                )
            }
        })?;
        if !providerhttp::is_header_safe_credential(key.reveal()) || key.reveal().contains(':') {
            return Err(defect());
        }
        Ok(key)
    }

    pub(crate) fn get(
        &self,
        path: &str,
        parameters: &[(&str, &str)],
        key: &SecretString,
        not_found: bool,
    ) -> Result<Reply, RequestError> {
        let mut url = format!("{}{path}", self.endpoint);
        if !parameters.is_empty() {
            let query = url::form_urlencoded::Serializer::new(String::new())
                .extend_pairs(parameters.iter().copied())
                .finish();
            url.push('?');
            url.push_str(&query);
        }
        let token = key.reveal();
        let encoded = STANDARD.encode(format!("{token}:X"));
        let request = ProviderHttpRequest::new("GET", url)
            .header("Accept", "application/json")
            .header("Authorization", format!("Basic {encoded}"));
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| transport_error())?;
        let status = response.status();
        let headers = response.headers().clone();
        let successful = (200..300).contains(&status);
        let body = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) if !successful => Vec::new(),
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return Err(RequestError::Branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Freshdesk response exceeded the configured limit",
                ));
            }
            Err(_) => return Err(transport_error()),
        };
        let delay = providerhttp::parse_retry_after(
            headers.get("Retry-After").unwrap_or_default(),
            SystemTime::now(),
        );
        let error = match status {
            200..=299 => None,
            429 => Some(RequestError::Retry(
                FailureKind::RateLimit,
                "Freshdesk rate limited the request",
                delay,
            )),
            408 | 500.. => Some(RequestError::Retry(
                FailureKind::Availability,
                "Freshdesk is unavailable",
                delay,
            )),
            404 if not_found => Some(RequestError::Branch(
                "notFound",
                FailureKind::NotFound,
                "Freshdesk found no such resource",
            )),
            _ => Some(RequestError::Branch(
                "providerRejected",
                rejection_kind(status),
                "Freshdesk rejected the request",
            )),
        };
        if let Some(error) = error {
            return Err(error);
        }
        if contains_secret(&body, token) || contains_secret(&body, &encoded) {
            return Err(RequestError::Branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Freshdesk response reflected credentials",
            ));
        }
        let request_id = headers
            .get("X-Request-Id")
            .filter(|id| {
                id.len() <= 128
                    && id
                        .bytes()
                        .all(|c| c.is_ascii_alphanumeric() || b"._:-".contains(&c))
                    && !id.contains(token)
                    && !id.contains(&encoded)
            })
            .unwrap_or_default()
            .to_owned();
        Ok(Reply {
            body,
            headers,
            request_id,
        })
    }
}

pub(crate) struct Reply {
    pub(crate) body: Vec<u8>,
    pub(crate) headers: ResponseHeaders,
    request_id: String,
}

impl Reply {
    pub(crate) fn receipt(&self, id: Option<i64>) -> Receipt {
        Receipt {
            provider_request_id: self.request_id.clone(),
            provider_object_id: id.map(|id| id.to_string()).unwrap_or_default(),
            ..Receipt::default()
        }
    }
}

pub(crate) enum RequestError {
    Branch(&'static str, FailureKind, &'static str),
    Retry(FailureKind, &'static str, f64),
}

impl RequestError {
    pub(crate) fn attempt<T: Default>(self, operation: &str, receipt: Receipt) -> QueryAttempt<T> {
        match self {
            Self::Branch(branch, kind, message) => QueryAttempt::branch(
                branch,
                T::default(),
                receipt,
                Some(Failure::new(kind, "freshdesk", operation, message)),
            ),
            Self::Retry(kind, message, delay) => {
                QueryAttempt::retry(Failure::new(kind, "freshdesk", operation, message), delay)
            }
        }
    }
}

fn valid_domain(domain: &str) -> bool {
    (1..=63).contains(&domain.len())
        && !domain.starts_with('-')
        && !domain.ends_with('-')
        && domain
            .bytes()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'-')
}

fn rejection_kind(status: u16) -> FailureKind {
    match status {
        300..=399 => FailureKind::Protocol,
        400 => FailureKind::Validation,
        401 => FailureKind::Authentication,
        403 => FailureKind::Authorization,
        404 => FailureKind::NotFound,
        409 => FailureKind::Conflict,
        _ => FailureKind::ProviderRejection,
    }
}

fn transport_error() -> RequestError {
    RequestError::Retry(FailureKind::Transport, "Freshdesk request failed", 0.0)
}

fn contains_secret(mut body: &[u8], secret: &str) -> bool {
    if body
        .windows(secret.len())
        .any(|part| part == secret.as_bytes())
    {
        return true;
    }
    if !body.contains(&b'\\') {
        return false;
    }
    while let Some(start) = body.iter().position(|&byte| byte == b'"') {
        let mut strings =
            serde_json::Deserializer::from_slice(&body[start..]).into_iter::<String>();
        let Some(Ok(value)) = strings.next() else {
            return false;
        };
        if value.contains(secret) {
            return true;
        }
        body = &body[start + strings.byte_offset()..];
    }
    false
}
