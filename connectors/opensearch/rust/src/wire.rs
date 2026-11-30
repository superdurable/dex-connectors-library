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
    pub message: &'static str,
}

impl Decision {
    pub fn branch(branch: &'static str, kind: FailureKind, message: &'static str) -> Self {
        Self {
            branch: Some(branch),
            kind,
            message,
            delay: 0.0,
        }
    }
    pub fn retry(kind: FailureKind, message: &'static str) -> Self {
        Self {
            branch: None,
            kind,
            message,
            delay: 0.0,
        }
    }
    pub fn invalid_input() -> Self {
        Self::branch(
            "defect",
            FailureKind::Validation,
            "Invalid OpenSearch operation input",
        )
    }
    pub fn invalid_response() -> Self {
        Self::branch(
            "invalidResponse",
            FailureKind::Protocol,
            "OpenSearch returned invalid document data",
        )
    }
    pub fn missing_index() -> Self {
        Self::branch(
            "indexNotFound",
            FailureKind::NotFound,
            "OpenSearch index was not found",
        )
    }
    pub fn failure(&self, operation: &str) -> Failure {
        Failure::new(self.kind, "opensearch", operation, self.message)
    }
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
            "OpenSearch rejected the operation",
        )
    }
    pub fn write_failure(&self) -> Decision {
        let body = &self.body;
        let empty_field = |name: &str| body[name].is_null() || body[name].as_str() == Some("");
        let error = &body["error"];
        let confirmed = error.as_str().is_some_and(|s| !s.trim().is_empty())
            || (error.is_object()
                && ["type", "reason"]
                    .iter()
                    .all(|key| error[key].is_null() || error[key].is_string())
                && ["type", "reason"]
                    .iter()
                    .any(|key| error[key].as_str().is_some_and(|s| !s.trim().is_empty())));
        if matches!(
            self.status,
            400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422
        ) && empty_field("_id")
            && empty_field("result")
            && confirmed
        {
            self.rejected()
        } else {
            let kind = if matches!(self.status, 401 | 403) {
                FailureKind::Transport
            } else {
                FailureKind::Availability
            };
            Decision::retry(kind, "OpenSearch did not confirm the write outcome")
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
    pub(crate) fn document_url(&self, index: &str, id: &str) -> Result<String, Decision> {
        if !valid_index(index) || id.is_empty() || id.len() > 512 || id.contains(['\r', '\n', '\0'])
        {
            return Err(Decision::invalid_input());
        }
        let mut path = format!("{}/{index}/_doc/", self.config.cluster_url);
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
        search: bool,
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
                    "OpenSearch credentials are invalid",
                )
            } else {
                Decision::retry(
                    FailureKind::Availability,
                    "OpenSearch credentials are temporarily unavailable",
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
                "OpenSearch credentials are invalid",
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
        let transport_kind = if search {
            FailureKind::Availability
        } else {
            FailureKind::Transport
        };
        let mut response = client
            .send_traced(&request)
            .map_err(|_| Decision::retry(transport_kind, "OpenSearch request failed"))?;
        let status = response.status();
        if matches!(status, 408 | 409 | 429 | 500..) {
            let mut decision = Decision::retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "OpenSearch is temporarily unavailable",
            );
            decision.delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or_default(),
                SystemTime::now(),
            );
            return Err(decision);
        }
        if search && status != 200 {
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
                providerhttp::ProviderHttpError::BodyTooLarge(_) if search => Decision::branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "OpenSearch response exceeded the configured limit",
                ),
                providerhttp::ProviderHttpError::BodyTooLarge(_) => Decision::retry(
                    FailureKind::ResponseTooLarge,
                    "OpenSearch response exceeded the configured limit",
                ),
                _ => Decision::retry(transport_kind, "OpenSearch response was interrupted"),
            })?;
        Ok(Response {
            status,
            body: serde_json::from_slice(&bytes).unwrap_or(Value::Null),
        })
    }
}
