// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, status_response::StatusResponse};

use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use sha1::{Digest, Sha1};
use std::{
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Read the online presence of one IM user.
pub struct CheckUserOnlineOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    nonce: Arc<dyn Fn() -> Option<[u8; 9]> + Send + Sync>,
}
impl CheckUserOnlineOperation {
    /// Bind a clock and a fresh nine-byte nonce source for each signed request.
    pub fn with_signing_sources(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
        nonce: impl Fn() -> Option<[u8; 9]> + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
            nonce: Arc::new(nonce),
        }
    }
}

impl Query for CheckUserOnlineOperation {
    type Input = CheckUserOnlineInput;
    type Output = CheckUserOnlineOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::CheckUserOnline::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let user_id = &input.user_id;
        if !(1..=64).contains(&user_id.len())
            || !user_id.bytes().all(|byte| byte.is_ascii_alphanumeric())
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "RongCloud userId is invalid",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(&credentials.app_key, 512)
                    && valid_credential(credentials.app_secret.reveal(), 512) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "RongCloud app credentials are unavailable or invalid",
                );
            }
        };
        let Some(bytes) = (self.nonce)() else {
            return failed(
                "defect",
                FailureKind::Availability,
                "request nonce is unavailable",
            );
        };
        let nonce = hex::encode(bytes);
        let timestamp = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(elapsed) => elapsed.as_millis() as i128,
            Err(earlier) => -(earlier.duration().as_nanos().div_ceil(1_000_000) as i128),
        };
        let mut digest = Sha1::new();
        digest.update(credentials.app_secret.reveal().as_bytes());
        digest.update(nonce.as_bytes());
        digest.update(timestamp.to_string().as_bytes());
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/user/checkOnline.json", self.client.base_url),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/x-www-form-urlencoded")
        .header("App-Key", &credentials.app_key)
        .header("Nonce", nonce)
        .header("Timestamp", timestamp.to_string())
        .header("Signature", hex::encode(digest.finalize()))
        .body(format!("userId={user_id}").into_bytes());
        let mut response = match self.client.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "RongCloud status request failed",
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
                        "RongCloud rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "RongCloud status is temporarily unavailable",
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
                    &format!("RongCloud rejected status request with HTTP {status}"),
                );
            }
        }
        let body =
            match providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes) {
                Ok(body) => body,
                Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                    return failed(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "RongCloud response exceeded the configured limit",
                    );
                }
                Err(_) => {
                    return retry(
                        FailureKind::Availability,
                        "RongCloud response was interrupted",
                        0.0,
                    );
                }
            };
        decode_status(&body, delay).unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "RongCloud returned invalid status data",
            )
        })
    }
}
/// Bind the online status query to its manifest retry defaults and application branches.
pub fn new_check_user_online_step<I>(
    config: QueryStepConfig<I, CheckUserOnlineOperation>,
) -> Result<QueryStep<I, CheckUserOnlineOperation>, ValidationError> {
    if config.connection.provider != "rongcloud" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_status(body: &[u8], delay: f64) -> Option<QueryAttempt<CheckUserOnlineOutput>> {
    let response = StatusResponse::decode(body)?;
    let code = response.code?;
    let outcome = match code {
        1008 | 20607 => retry(
            FailureKind::RateLimit,
            "RongCloud rate limited the query",
            delay,
        ),
        1050 => retry(
            FailureKind::Availability,
            "RongCloud timed out internally",
            delay,
        ),
        200 => {
            let is_online = match response.status.as_deref()? {
                "0" => false,
                "1" => true,
                _ => return None,
            };
            QueryAttempt::branch(
                "checked",
                CheckUserOnlineOutput { is_online },
                Receipt::default(),
                None,
            )
        }
        _ => failed(
            "providerRejected",
            if matches!(code, 1001 | 1004) {
                FailureKind::Authentication
            } else {
                FailureKind::ProviderRejection
            },
            &format!("RongCloud rejected the query with code {code}"),
        ),
    };
    Some(outcome)
}

fn valid_credential(value: &str, limit: usize) -> bool {
    !value.is_empty()
        && value.len() <= limit
        && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<CheckUserOnlineOutput> {
    QueryAttempt::branch(
        branch,
        CheckUserOnlineOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "rongcloud", "checkUserOnline", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<CheckUserOnlineOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "rongcloud", "checkUserOnline", message),
        delay,
    )
}
