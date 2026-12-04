// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::Client;
use base64::Engine;
use dex_connectors_sdk::{
    Call, Failure, FailureKind, projectconfig::ProjectConfigError, providerhttp,
};
use serde_json::Value;
use std::time::SystemTime;

pub(crate) struct Decision {
    pub branch: Option<&'static str>,
    pub kind: FailureKind,
    pub delay: f64,
    pub can_resend: bool,
    pub message: &'static str,
}

impl Decision {
    pub fn branch(branch: &'static str, kind: FailureKind, message: &'static str) -> Self {
        Self {
            branch: Some(branch),
            kind,
            message,
            delay: 0.0,
            can_resend: false,
        }
    }
    pub fn retry(kind: FailureKind, message: &'static str) -> Self {
        Self {
            branch: None,
            kind,
            message,
            delay: 0.0,
            can_resend: false,
        }
    }
    pub fn invalid_input() -> Self {
        Self::branch(
            "defect",
            FailureKind::Validation,
            "Invalid Elasticsearch operation input",
        )
    }
    pub fn invalid_response() -> Self {
        Self::branch(
            "invalidResponse",
            FailureKind::Protocol,
            "Elasticsearch returned invalid document data",
        )
    }
    pub fn missing_index() -> Self {
        Self::branch(
            "indexNotFound",
            FailureKind::NotFound,
            "Elasticsearch index was not found",
        )
    }
    pub fn failure(&self, operation: &str) -> Failure {
        Failure::new(self.kind, "elasticsearch", operation, self.message)
    }
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub(crate) enum RequestKind {
    Creation(std::time::Instant),
    Document,
    Search,
    Index,
}

pub(crate) struct Response {
    pub status: u16,
    pub body: Value,
}
impl Response {
    pub fn rejected(&self) -> Decision {
        let kind = match self.status {
            401 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            _ => FailureKind::ProviderRejection,
        };
        Decision::branch(
            "providerRejected",
            kind,
            "Elasticsearch rejected the operation",
        )
    }
    pub fn write_failure(&self) -> Decision {
        let body = &self.body;
        if matches!(
            self.status,
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
        ) && body["error"]["type"]
            .as_str()
            .is_some_and(|value| !value.is_empty())
            && ["_id", "_index", "result", "acknowledged"]
                .iter()
                .all(|key| body.get(key).is_none())
        {
            self.rejected()
        } else {
            Decision::retry(
                FailureKind::Availability,
                "Elasticsearch did not confirm the write outcome",
            )
        }
    }
}

pub(crate) fn valid_index(index: &str) -> bool {
    !index.is_empty()
        && index.len() <= 255
        && !matches!(index, "." | "..")
        && !index.starts_with(['-', '_'])
        && index.bytes().all(|b| {
            b.is_ascii_lowercase() || b.is_ascii_digit() || matches!(b, b'.' | b'-' | b'_')
        })
}

impl Client {
    pub(crate) fn document_url(
        &self,
        index: &str,
        endpoint: &str,
        id: &str,
    ) -> Result<String, Decision> {
        if !valid_index(index) || id.is_empty() || id.len() > 512 || id.contains(['\r', '\n', '\0'])
        {
            return Err(Decision::invalid_input());
        }
        let mut path = format!("{}/{index}/{endpoint}/", self.config.cluster_url);
        for byte in id.bytes() {
            if byte.is_ascii_alphanumeric() || b"-_.~$&+:=@".contains(&byte) {
                path.push(char::from(byte));
            } else {
                use std::fmt::Write;
                write!(path, "%{byte:02X}").expect("writing to a String cannot fail");
            }
        }
        Ok(path)
    }
    pub(crate) fn send(
        &self,
        call: &Call<'_>,
        method: &str,
        url: String,
        payload: Option<Vec<u8>>,
        kind: RequestKind,
    ) -> Result<Response, Decision> {
        let material = self.credentials.resolve(call).map_err(|error| {
            let terminal = dex_connectors_sdk::is_reauthorization_required(error.as_ref())
                || error
                    .downcast_ref::<ProjectConfigError>()
                    .is_some_and(|cause| match cause {
                        ProjectConfigError::ObjectNotFound
                        | ProjectConfigError::ConnectionNotSelected
                        | ProjectConfigError::BrokerRejected(_) => true,
                        ProjectConfigError::Invalid(message) => matches!(
                            message.as_str(),
                            "project credential decoding failed"
                                | "shared project credential decoding failed"
                                | "expired project credential requires refresh"
                        ),
                        _ => false,
                    });
            if terminal {
                Decision::branch(
                    "defect",
                    FailureKind::Authentication,
                    "Elasticsearch credentials are invalid",
                )
            } else {
                Decision::retry(
                    FailureKind::Availability,
                    "Elasticsearch credentials are temporarily unavailable",
                )
            }
        })?;
        if material.username.is_empty()
            || material.username.contains([':', '\r', '\n', '\0'])
            || !providerhttp::is_header_safe_credential(material.password.reveal())
        {
            return Err(Decision::branch(
                "defect",
                FailureKind::Authentication,
                "Elasticsearch credentials are invalid",
            ));
        }
        let basic = base64::engine::general_purpose::STANDARD.encode(format!(
            "{}:{}",
            material.username,
            material.password.reveal()
        ));
        let client = if url.starts_with("http://") {
            &self.local_http
        } else {
            &self.public_http
        };
        let mut request = providerhttp::ProviderHttpRequest::new(method, url)
            .header("Accept", "application/json")
            .header("Authorization", format!("Basic {basic}"));
        if let Some(body) = payload {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        let transport_kind = if kind == RequestKind::Search {
            FailureKind::Availability
        } else {
            FailureKind::Transport
        };
        let mut response = match kind {
            RequestKind::Creation(deadline) => client.send_traced_before(&request, deadline),
            _ => client.send_traced(&request),
        }
        .map_err(|_| Decision::retry(transport_kind, "Elasticsearch request failed"))?;
        let status = response.status();
        if matches!(status, 408 | 429 | 500..)
            || (status == 409 && matches!(kind, RequestKind::Document | RequestKind::Search))
        {
            let mut decision = Decision::retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Elasticsearch is temporarily unavailable",
            );
            decision.can_resend = matches!(status, 429 | 503);
            decision.delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or_default(),
                SystemTime::now(),
            );
            return Err(decision);
        }
        if kind == RequestKind::Search && status != 200 {
            return Err(if status == 404 {
                Decision::missing_index()
            } else {
                Response {
                    status,
                    body: Value::Null,
                }
                .rejected()
            });
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.config.max_response_bytes)
            .map_err(|error| match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) if kind == RequestKind::Search => {
                    Decision::branch(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Elasticsearch response exceeded the configured limit",
                    )
                }
                providerhttp::ProviderHttpError::BodyTooLarge(_) => Decision::retry(
                    FailureKind::ResponseTooLarge,
                    "Elasticsearch response exceeded the configured limit",
                ),
                _ => Decision::retry(transport_kind, "Elasticsearch response was interrupted"),
            })?;
        Ok(Response {
            status,
            body: serde_json::from_slice(&bytes).unwrap_or(Value::Null),
        })
    }
}
