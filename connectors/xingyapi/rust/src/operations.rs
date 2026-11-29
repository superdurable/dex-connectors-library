// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, status_response::StatusResponse};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the login status for one managed Enterprise WeChat instance.
pub struct GetInstanceOnlineStatusOperation(pub(crate) Arc<Client>);

impl Query for GetInstanceOnlineStatusOperation {
    type Input = GetInstanceOnlineStatusInput;
    type Output = GetInstanceOnlineStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInstanceOnlineStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let suffix = input.instance_guid.strip_prefix("inst_").unwrap_or("");
        if !(1..=128).contains(&suffix.len())
            || !suffix
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'_' | b'-'))
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "XingyAPI requires an inst_xxxx instance GUID",
            );
        }
        let credentials = match self.0.credentials.resolve(call) {
            Ok(credentials) if valid_credential(credentials.reveal(), 1024) => credentials,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "XingyAPI API key is unavailable or invalid",
                );
            }
        };
        let body = serde_json::json!({"instance_guid":input.instance_guid})
            .to_string()
            .into_bytes();
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://api.xingyapi.com/api/personal/getInfo",
        )
        .header("X-Nebula-Key", credentials.reveal())
        .header("Content-Type", "application/json")
        .header("Accept", "application/json")
        .body(body);
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "XingyAPI instance request failed",
                    0.0,
                );
            }
        };
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
            408 | 429 | 500.. => {
                return if status == 429 {
                    retry(
                        FailureKind::RateLimit,
                        "XingyAPI rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "XingyAPI instance service is temporarily unavailable",
                        delay,
                    )
                };
            }
            200 => {}
            _ => {
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return failed(
                    "providerRejected",
                    kind,
                    &format!("XingyAPI rejected instance request with HTTP {status}"),
                );
            }
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "XingyAPI response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "XingyAPI response was interrupted",
                    0.0,
                );
            }
        };
        decode_status(&body, delay).unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid XingyAPI instance status",
            )
        })
    }
}
/// Bind the instance status query to its manifest retry defaults and application branches.
pub fn new_get_instance_online_status_step<I>(
    config: QueryStepConfig<I, GetInstanceOnlineStatusOperation>,
) -> Result<QueryStep<I, GetInstanceOnlineStatusOperation>, ValidationError> {
    if config.connection.provider != "xingyapi" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_status(body: &[u8], delay: f64) -> Option<QueryAttempt<GetInstanceOnlineStatusOutput>> {
    let response = StatusResponse::decode(body)?;
    let ok = response.ok?;
    let code = response.code?;
    let value = match code {
        50001 if !ok && response.message == "no account is currently logged in on this device" => {
            GetInstanceOnlineStatusOutput::default()
        }
        50000 => {
            return Some(retry(
                FailureKind::Availability,
                "XingyAPI upstream service is temporarily unavailable",
                delay,
            ));
        }
        0 => {
            let id = response.account_id?;
            if !ok || !(1..=20).contains(&id.len()) || !id.bytes().all(|b| b.is_ascii_digit()) {
                return None;
            }
            if id == "0" {
                GetInstanceOnlineStatusOutput::default()
            } else {
                GetInstanceOnlineStatusOutput {
                    is_online: true,
                    account_id: id,
                }
            }
        }
        _ => {
            let kind = match code {
                401 => FailureKind::Authentication,
                40301 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Some(failed(
                "providerRejected",
                kind,
                &format!("XingyAPI rejected instance request with code {code}"),
            ));
        }
    };
    Some(QueryAttempt::branch(
        "checked",
        value,
        Receipt::default(),
        None,
    ))
}

fn valid_credential(value: &str, limit: usize) -> bool {
    !value.is_empty()
        && value.len() <= limit
        && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn failed(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<GetInstanceOnlineStatusOutput> {
    QueryAttempt::branch(
        branch,
        GetInstanceOnlineStatusOutput::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            "xingyapi",
            "getInstanceOnlineStatus",
            message,
        )),
    )
}
fn retry(
    kind: FailureKind,
    message: &str,
    delay: f64,
) -> QueryAttempt<GetInstanceOnlineStatusOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "xingyapi", "getInstanceOnlineStatus", message),
        delay,
    )
}
