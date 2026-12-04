// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::Client;
use base64::Engine;
use dex_connectors_sdk::{
    Call, Failure, FailureKind, QueryAttempt, Receipt, projectconfig::ProjectConfigError,
    providerhttp,
};
use serde::de::{self, MapAccess, Visitor};
use serde::{Deserialize, Deserializer};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, fmt, time::SystemTime};

pub(crate) struct DispatchFailure {
    pub kind: FailureKind,
    pub message: String,
    pub status: Option<u16>,
    pub delay: f64,
}
impl DispatchFailure {
    pub fn new(kind: FailureKind, msg: &str) -> Self {
        Self {
            kind,
            message: msg.into(),
            status: None,
            delay: 0.0,
        }
    }
    pub fn failure(&self, op: &str) -> Failure {
        let message = if let Some(status) = self.status {
            let action = match op {
                "trackEvent" => "event import",
                "exportEvents" => "raw export",
                "queryProfiles" => "profile query",
                "listSavedCohorts" => "cohort query",
                _ => unreachable!("unknown Mixpanel operation"),
            };
            format!("Mixpanel rejected {action} with HTTP {status}")
        } else {
            self.message.clone()
        };
        Failure::new(self.kind, "mixpanel", op, message)
    }
    pub fn query<O: Default>(&self, op: &str) -> QueryAttempt<O> {
        let branch = match (self.status, self.kind) {
            (Some(_), _) => "providerRejected",
            (None, FailureKind::Authentication | FailureKind::Validation) => "defect",
            (None, FailureKind::ResponseTooLarge | FailureKind::Protocol) => "invalidResponse",
            _ => return QueryAttempt::retry(self.failure(op), self.delay),
        };
        QueryAttempt::branch(
            branch,
            O::default(),
            Receipt::default(),
            Some(self.failure(op)),
        )
    }
}
impl Client {
    pub(crate) fn send(
        &self,
        call: &Call<'_>,
        method: &str,
        url: String,
        payload: Option<(Vec<u8>, &str)>,
    ) -> Result<Vec<u8>, DispatchFailure> {
        let credentials = self.credentials.resolve(call).map_err(|error| {
            let terminal = dex_connectors_sdk::is_reauthorization_required(error.as_ref())
                || error
                    .downcast_ref::<ProjectConfigError>()
                    .is_some_and(|e| match e {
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
                DispatchFailure::new(
                    FailureKind::Authentication,
                    "Mixpanel credentials are unavailable or invalid",
                )
            } else {
                DispatchFailure::new(
                    FailureKind::Availability,
                    "Mixpanel credentials are temporarily unavailable",
                )
            }
        })?;
        let username = credentials.service_account_username.reveal();
        let secret = credentials.service_account_secret.reveal();
        if !providerhttp::is_header_safe_credential(username)
            || !providerhttp::is_header_safe_credential(secret)
        {
            return Err(DispatchFailure::new(
                FailureKind::Authentication,
                "Mixpanel credentials are unavailable or invalid",
            ));
        }
        let basic =
            base64::engine::general_purpose::STANDARD.encode(format!("{username}:{secret}"));
        let http = if url.starts_with("http://") {
            &self.local_http
        } else {
            &self.public_http
        };
        let mut request = providerhttp::ProviderHttpRequest::new(method, url)
            .header("Authorization", format!("Basic {basic}"))
            .header(
                "Accept",
                if method == "GET" {
                    "text/plain"
                } else {
                    "application/json"
                },
            );
        if let Some((body, content_type)) = payload {
            request = request.body(body).header("Content-Type", content_type);
        }
        let mut response = http.send_traced(&request).map_err(|_| {
            DispatchFailure::new(FailureKind::Transport, "Mixpanel response is unavailable")
        })?;
        let status = response.status();
        match status {
            200 => {}
            408 | 409 | 429 | 500.. => {
                let mut failure = DispatchFailure::new(
                    FailureKind::Availability,
                    "Mixpanel is temporarily unavailable",
                );
                failure.delay = providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or_default(),
                    SystemTime::now(),
                );
                return Err(failure);
            }
            _ => {
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                let mut failure = DispatchFailure::new(
                    kind,
                    &format!("Mixpanel rejected request with HTTP {status}"),
                );
                failure.status = Some(status);
                return Err(failure);
            }
        }
        providerhttp::read_bounded_body(&mut response, self.config.max_response_bytes).map_err(
            |error| match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => DispatchFailure::new(
                    FailureKind::ResponseTooLarge,
                    "Mixpanel response exceeded the limit",
                ),
                _ => DispatchFailure::new(
                    FailureKind::Availability,
                    "Mixpanel response was interrupted",
                ),
            },
        )
    }
}
#[derive(Default)]
pub(crate) struct Fields<'a>(BTreeMap<String, &'a RawValue>);
impl<'de> Deserialize<'de> for Fields<'de> {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        struct FieldVisitor;
        impl<'de> Visitor<'de> for FieldVisitor {
            type Value = Fields<'de>;
            fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                f.write_str("a Mixpanel object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut entries: A) -> Result<Self::Value, A::Error> {
                let mut fields = BTreeMap::new();
                while let Some((key, value)) = entries.next_entry::<String, &'de RawValue>()? {
                    fields.insert(key.to_ascii_lowercase(), value);
                }
                Ok(Fields(fields))
            }
            fn visit_unit<E: de::Error>(self) -> Result<Self::Value, E> {
                Ok(Fields::default())
            }
        }
        deserializer.deserialize_any(FieldVisitor)
    }
}
impl<'a> Fields<'a> {
    pub fn raw(&self, key: &str) -> &'a str {
        self.0.get(key).map_or("null", |v| v.get())
    }
    pub fn text(&self, key: &str) -> serde_json::Result<String> {
        Ok(serde_json::from_str::<Option<String>>(self.raw(key))?.unwrap_or_default())
    }
    pub fn integer(&self, key: &str) -> serde_json::Result<i64> {
        Ok(serde_json::from_str::<Option<i64>>(self.raw(key))?.unwrap_or_default())
    }
}
