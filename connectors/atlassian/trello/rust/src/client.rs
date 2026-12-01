// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk as sdk;
use sdk::projectconfig::{
    ConnectionKey, LoadedProject, ProjectConfigError, ProjectCredentialProvider,
};
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt, SecretString,
    ValidationError,
};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// Application API key and the Trello user's token.
#[derive(Clone)]
pub struct Credentials {
    /// Private Trello API key.
    pub api_key: SecretString,
    /// Private Trello member token.
    pub token: SecretString,
}

/// Settings for the Trello API connection.
pub struct Config {
    /// Public API or a compatible gateway. Empty selects Trello's API.
    pub endpoint: String,
    /// Maximum response body in bytes. Zero selects 4 MiB.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: "https://api.trello.com/1".into(),
            max_response_bytes: 4 << 20,
        }
    }
}

/// A redirect-safe Trello binding that resolves its credentials on each call.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credential_provider: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}

impl Client {
    /// Bind a Trello project connection and its saved endpoint and response limit.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("trello", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Trello connection is missing")?;
        if entry.provider != "trello" {
            return Err("Trello project provider differs".into());
        }
        let settings = entry.configuration.to_json_object()?;
        let mut config = Config::default();
        for (name, value) in settings {
            match name.as_str() {
                "endpoint" | "maxResponseBytes" | "pollInterval"
                    if value.is_null() || value.as_str() == Some("") => {}
                "endpoint" => {
                    config.endpoint = value.as_str().ok_or("Invalid Trello endpoint")?.to_owned()
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|number| usize::try_from(number).ok())
                        .ok_or("Invalid Trello response limit")?
                }
                "pollInterval" => {
                    let interval = value.as_u64().ok_or("Invalid Trello polling interval")?;
                    if interval != 0 && interval < 10_000_000_000 {
                        return Err("Trello poll interval must be at least ten seconds".into());
                    }
                }
                _ => return Err("Unknown Trello connection setting".into()),
            }
        }
        let credential_provider = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                let secret = |name| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or_else(|| "Missing Trello credential".to_owned())
                };
                Ok(Credentials {
                    api_key: secret("api_key")?,
                    token: secret("token")?,
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(credential_provider))?)
    }

    /// Construct a Trello client. HTTP is restricted to a loopback endpoint.
    pub fn new(
        config: Config,
        credential_provider: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let endpoint = endpoint(&config.endpoint)?;
        let policy = if endpoint.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        Self::with_http_client(
            &endpoint,
            config.max_response_bytes,
            credential_provider,
            ProviderHttpClient::new(Duration::from_secs(20), policy)?,
        )
    }

    /// Supply a transport for a Trello-compatible endpoint. Zero response limit selects 4 MiB.
    pub fn with_http_client(
        endpoint_url: &str,
        max_response_bytes: usize,
        credential_provider: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        Ok(Self {
            endpoint: endpoint(endpoint_url)?,
            max_response_bytes: if max_response_bytes == 0 {
                4 << 20
            } else {
                max_response_bytes
            },
            credential_provider,
            http,
        })
    }

    pub(crate) fn get(&self, call: &Call<'_>, path: &str) -> Result<Reply, ReadError> {
        let credentials = self.credential_provider.resolve(call).map_err(|error| {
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
                ReadError::credentials()
            } else {
                ReadError::Retry(
                    FailureKind::Availability,
                    "Trello credentials could not be read",
                    0.0,
                )
            }
        })?;
        let api_key = credentials.api_key.reveal();
        let token = credentials.token.reveal();
        if !quoted_header_safe(api_key) || !quoted_header_safe(token) {
            return Err(ReadError::credentials());
        }
        let authorization =
            format!(r#"OAuth oauth_consumer_key="{api_key}", oauth_token="{token}""#);
        let mut response = self
            .http
            .send_traced(
                &ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                    .header("Accept", "application/json")
                    .header("Authorization", authorization),
            )
            .map_err(|_| ReadError::transport())?;
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or_default(),
            SystemTime::now(),
        );
        let refusal = |branch, kind| {
            Err(ReadError::Branch(
                branch,
                kind,
                "Trello rejected the card request",
            ))
        };
        match status {
            200..=299 => {}
            429 => {
                return Err(ReadError::Retry(
                    FailureKind::RateLimit,
                    "Trello rate limited the request",
                    if delay > 0.0 { delay } else { 10.0 },
                ));
            }
            408 | 500.. => {
                return Err(ReadError::Retry(
                    FailureKind::Availability,
                    "Trello is temporarily unavailable",
                    delay,
                ));
            }
            404 => return refusal("notFound", FailureKind::NotFound),
            400 => return refusal("providerRejected", FailureKind::Validation),
            401 => return refusal("providerRejected", FailureKind::Authentication),
            403 => return refusal("providerRejected", FailureKind::Authorization),
            409 => return refusal("providerRejected", FailureKind::Conflict),
            status if (400..=499).contains(&status) => {
                return refusal("providerRejected", FailureKind::ProviderRejection);
            }
            _ => return refusal("invalidResponse", FailureKind::Protocol),
        }
        let request_id = response
            .headers()
            .get("Atl-Request-Id")
            .filter(|id| {
                (1..=64).contains(&id.len())
                    && id
                        .bytes()
                        .all(|byte| byte.is_ascii_alphanumeric() || byte == b'-')
                    && !id.contains(api_key)
                    && !id.contains(token)
            })
            .unwrap_or_default()
            .to_owned();
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => ReadError::Branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Trello response exceeded the configured limit",
                ),
                _ => ReadError::transport(),
            })?;
        let document: serde_json::Value =
            serde_json::from_slice(&body).map_err(|_| ReadError::malformed())?;
        if [api_key, token].iter().any(|secret| {
            body.windows(secret.len())
                .any(|bytes| bytes == secret.as_bytes())
                || reflects_secret(&document, secret)
        }) {
            return Err(ReadError::Branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Trello response reflected credentials",
            ));
        }
        Ok(Reply {
            document,
            request_id,
        })
    }
}

pub(crate) struct Reply {
    pub(crate) document: serde_json::Value,
    request_id: String,
}

impl Reply {
    pub(crate) fn receipt(&self, id: &str) -> Receipt {
        Receipt {
            provider_object_id: id.into(),
            provider_request_id: self.request_id.clone(),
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
            "Trello returned invalid card data",
        )
    }

    fn credentials() -> Self {
        Self::Branch(
            "defect",
            FailureKind::Authentication,
            "Trello key or token is unavailable or malformed",
        )
    }

    fn transport() -> Self {
        Self::Retry(FailureKind::Transport, "Trello request failed", 0.0)
    }

    pub(crate) fn attempt<T: Default>(self, operation: &str, receipt: Receipt) -> QueryAttempt<T> {
        let failure = |kind, message| Failure::new(kind, "trello", operation, message);
        match self {
            Self::Branch(branch, kind, message) => {
                QueryAttempt::branch(branch, T::default(), receipt, Some(failure(kind, message)))
            }
            Self::Retry(kind, message, delay) => QueryAttempt::retry(failure(kind, message), delay),
        }
    }
}

fn endpoint(value: &str) -> Result<String, ValidationError> {
    let endpoint = if value.is_empty() {
        Config::default().endpoint
    } else {
        value.into()
    };
    if endpoint.contains('\\') {
        return Err(ValidationError::new("Invalid Trello endpoint"));
    }
    providerhttp::validate_base_url(&endpoint)
}

fn quoted_header_safe(value: &str) -> bool {
    providerhttp::is_header_safe_credential(value) && !value.contains(['"', '\\', ','])
}

fn reflects_secret(value: &serde_json::Value, secret: &str) -> bool {
    match value {
        serde_json::Value::String(text) => text.contains(secret),
        serde_json::Value::Array(values) => {
            values.iter().any(|child| reflects_secret(child, secret))
        }
        serde_json::Value::Object(fields) => fields
            .iter()
            .any(|(name, child)| name.contains(secret) || reflects_secret(child, secret)),
        _ => false,
    }
}
