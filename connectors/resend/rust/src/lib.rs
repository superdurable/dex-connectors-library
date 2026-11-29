// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read sent emails, global contacts, and sending domains from Resend through Dex Query Steps.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
mod queries;
use dex_connectors_sdk as sdk;
pub use queries::*;
use sdk::projectconfig::{
    ConnectionKey, LoadedProject, ProjectConfigError, ProjectCredentialProvider,
};
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    is_header_safe_credential, parse_retry_after, read_bounded_body, validate_base_url,
};
use sdk::{
    Call, CredentialError, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt,
    SecretString, ValidationError,
};
use std::sync::Arc;
use std::time::{Duration, SystemTime};

/// Resend API settings shared by calls on one connection.
pub struct Config {
    /// API base URL. An empty string selects Resend's HTTPS endpoint.
    pub base_url: String,
    /// Maximum time per request. Zero selects 15 seconds.
    pub timeout: Duration,
    /// Maximum successful response body in bytes. Zero selects 2 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.resend.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2_097_152,
        }
    }
}

/// Private material resolved from the named Dex connection on each attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Resend API key authorized for the requested resource.
    pub api_key: SecretString,
}

/// Shared immutable Resend settings, credential source and redirect-safe HTTP client.
pub struct Client {
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    max_response_bytes: usize,
}

impl Client {
    /// Open a named Dex project connection. Credential rotations apply on its next provider call.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("resend", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Resend connection is missing")?;
        if entry.provider != "resend" {
            return Err("Resend connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Resend API URL")?.into()
                }
                "timeout" | "maxResponseBytes" if value.as_i64() == Some(0) => {}
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n > 0)
                            .ok_or("invalid Resend timeout")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Resend response limit")?
                }
                _ => return Err("unknown Resend configuration field".into()),
            }
        }
        let credentials = ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("invalid Resend credential fields".into());
                }
                Ok(Credentials {
                    api_key: SecretString::new(
                        fields
                            .get("api_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("invalid Resend API key")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Validate settings and bind per-call credentials without contacting Resend.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config.base_url.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            credentials,
            http,
            config.max_response_bytes,
        )
    }

    /// Bind a caller-owned transport and API base URL. The response byte limit must be positive.
    pub fn with_http_client(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Resend response limit must be positive",
            ));
        }
        Ok(Self {
            base_url: validate_base_url(base_url)?,
            credentials,
            http,
            max_response_bytes,
        })
    }

    /// Bind the getEmail query to this client.
    pub fn get_email(self: &Arc<Self>) -> GetEmailOperation {
        GetEmailOperation(self.clone())
    }
    /// Bind the listEmails query to this client.
    pub fn list_emails(self: &Arc<Self>) -> ListEmailsOperation {
        ListEmailsOperation(self.clone())
    }
    /// Bind the getContact query to this client.
    pub fn get_contact(self: &Arc<Self>) -> GetContactOperation {
        GetContactOperation(self.clone())
    }
    /// Bind the listContacts query to this client.
    pub fn list_contacts(self: &Arc<Self>) -> ListContactsOperation {
        ListContactsOperation(self.clone())
    }
    /// Bind the getDomain query to this client.
    pub fn get_domain(self: &Arc<Self>) -> GetDomainOperation {
        GetDomainOperation(self.clone())
    }
    /// Bind the listDomains query to this client.
    pub fn list_domains(self: &Arc<Self>) -> ListDomainsOperation {
        ListDomainsOperation(self.clone())
    }
    /// Bind the getSegment query to this client.
    pub fn get_segment(self: &Arc<Self>) -> GetSegmentOperation {
        GetSegmentOperation(self.clone())
    }
    /// Bind the listSegments query to this client.
    pub fn list_segments(self: &Arc<Self>) -> ListSegmentsOperation {
        ListSegmentsOperation(self.clone())
    }
    /// Bind the getTopic query to this client.
    pub fn get_topic(self: &Arc<Self>) -> GetTopicOperation {
        GetTopicOperation(self.clone())
    }
    /// Bind the listTopics query to this client.
    pub fn list_topics(self: &Arc<Self>) -> ListTopicsOperation {
        ListTopicsOperation(self.clone())
    }
    /// Bind the getBroadcast query to this client.
    pub fn get_broadcast(self: &Arc<Self>) -> GetBroadcastOperation {
        GetBroadcastOperation(self.clone())
    }
    /// Bind the listBroadcasts query to this client.
    pub fn list_broadcasts(self: &Arc<Self>) -> ListBroadcastsOperation {
        ListBroadcastsOperation(self.clone())
    }

    fn read<Output: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: &str,
        success: &str,
        decode: impl FnOnce(&provider_fields::ProviderFields) -> Option<Output>,
    ) -> QueryAttempt<Output> {
        let credentials = match self.credentials.resolve(call) {
            Ok(material)
                if !material.api_key.reveal().trim().is_empty()
                    && is_header_safe_credential(material.api_key.reveal()) =>
            {
                material
            }
            Err(error) if !terminal_credential(&error) => {
                return retry(
                    operation,
                    FailureKind::Availability,
                    "connection credentials are temporarily unavailable",
                    0.0,
                );
            }
            _ => {
                return failed(
                    operation,
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials or request are invalid",
                );
            }
        };
        let request = ProviderHttpRequest::new("GET", format!("{}{path}", self.base_url))
            .header(
                "Authorization",
                format!("Bearer {}", credentials.api_key.reveal()),
            )
            .header("Accept", "application/json")
            .header("User-Agent", "superdurable-resend/0.1");
        let mut response = match self.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => {
                return retry(
                    operation,
                    FailureKind::Availability,
                    "provider request failed",
                    0.0,
                );
            }
        };
        let status = response.status();
        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return if status == 429 {
                retry(
                    operation,
                    FailureKind::RateLimit,
                    "provider rate limited the request",
                    delay,
                )
            } else {
                retry(
                    operation,
                    FailureKind::Availability,
                    "provider is temporarily unavailable",
                    delay,
                )
            };
        }
        if status == 404 && success == "found" {
            return failed(
                operation,
                "notFound",
                FailureKind::NotFound,
                "provider resource was not found",
            );
        }
        if status != 200 {
            return failed(
                operation,
                "providerRejected",
                FailureKind::ProviderRejection,
                &format!("provider rejected the request with HTTP {status}"),
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    operation,
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "provider response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    operation,
                    FailureKind::Availability,
                    "provider response was interrupted",
                    0.0,
                );
            }
        };
        let fields = serde_json::from_str(&String::from_utf8_lossy(&body)).ok();
        match fields.as_ref().and_then(decode) {
            Some(value) => QueryAttempt::branch(success, value, Receipt::default(), None),
            None => failed(
                operation,
                "invalidResponse",
                FailureKind::Protocol,
                "provider response is incomplete or malformed",
            ),
        }
    }
}

fn terminal_credential(error: &CredentialError) -> bool {
    if sdk::is_reauthorization_required(error.as_ref()) {
        return true;
    }
    let mut cause = Some(error.as_ref() as &(dyn std::error::Error + 'static));
    for _ in 0..32 {
        let Some(current) = cause else {
            break;
        };
        match current.downcast_ref::<ProjectConfigError>() {
            Some(
                ProjectConfigError::ObjectNotFound
                | ProjectConfigError::BrokerRejected(_)
                | ProjectConfigError::ConnectionNotSelected,
            ) => return true,
            Some(ProjectConfigError::Invalid(reason))
                if matches!(
                    reason.as_str(),
                    "project credential decoding failed"
                        | "shared project credential decoding failed"
                ) =>
            {
                return true;
            }
            _ => cause = current.source(),
        }
    }
    false
}

fn failed<Output: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<Output> {
    QueryAttempt::branch(
        branch,
        Output::default(),
        Receipt::default(),
        Some(Failure::new(kind, "resend", operation, message)),
    )
}
fn retry<Output>(
    operation: &str,
    kind: FailureKind,
    message: &str,
    delay: f64,
) -> QueryAttempt<Output> {
    QueryAttempt::retry(Failure::new(kind, "resend", operation, message), delay)
}
