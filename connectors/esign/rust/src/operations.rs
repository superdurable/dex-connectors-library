// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, status_response::StatusResponse};
use base64::Engine;
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use hmac::{Hmac, Mac};
use sha2::Sha256;
use std::{
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Read the numeric status of one signing flow.
pub struct GetSignFlowStatusOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl GetSignFlowStatusOperation {
    /// Bind the clock used for the provider timestamp in signed requests.
    pub fn with_clock(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
        }
    }
}

impl Query for GetSignFlowStatusOperation {
    type Input = GetSignFlowStatusInput;
    type Output = GetSignFlowStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSignFlowStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let flow_id = &input.sign_flow_id;
        if !(1..=128).contains(&flow_id.len())
            || !flow_id
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'_' | b'-'))
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "eSign signFlowId is invalid",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(&credentials.app_id, 1024)
                    && valid_credential(credentials.app_secret.reveal(), 1024) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "eSign app credentials are unavailable or invalid",
                );
            }
        };
        let path = format!("/v3/sign-flow/{flow_id}/detail");
        let canonical = format!("GET\n*/*\n\napplication/json; charset=UTF-8\n\n{path}");
        let mut mac = Hmac::<Sha256>::new_from_slice(credentials.app_secret.reveal().as_bytes())
            .expect("HMAC accepts any key length");
        mac.update(canonical.as_bytes());
        let signature =
            base64::engine::general_purpose::STANDARD.encode(mac.finalize().into_bytes());
        let timestamp = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(elapsed) => elapsed.as_millis() as i128,
            Err(earlier) => -(earlier.duration().as_nanos().div_ceil(1_000_000) as i128),
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("https://openapi.esign.cn{path}"),
        )
        .header("Accept", "*/*")
        .header("Content-Type", "application/json; charset=UTF-8")
        .header("X-Tsign-Open-App-Id", &credentials.app_id)
        .header("X-Tsign-Open-Auth-Mode", "Signature")
        .header("X-Tsign-Open-Ca-Timestamp", timestamp.to_string())
        .header("X-Tsign-Open-Ca-Signature", signature);
        let mut response = match self.client.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "ESign status request failed",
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
                        "ESign rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "eSign status is temporarily unavailable",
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
                    &format!("ESign rejected status request with HTTP {status}"),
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
                        "ESign response exceeded the configured limit",
                    );
                }
                Err(_) => {
                    return retry(
                        FailureKind::Availability,
                        "ESign response was interrupted",
                        0.0,
                    );
                }
            };
        decode_status(&body, flow_id).unwrap_or_else(|| {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "eSign returned invalid status data",
            )
        })
    }
}
/// Bind the signing status query to its manifest retry defaults and application branches.
pub fn new_get_sign_flow_status_step<I>(
    config: QueryStepConfig<I, GetSignFlowStatusOperation>,
) -> Result<QueryStep<I, GetSignFlowStatusOperation>, ValidationError> {
    if config.connection.provider != "esign" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_status(body: &[u8], flow_id: &str) -> Option<QueryAttempt<GetSignFlowStatusOutput>> {
    let response = StatusResponse::decode(body)?;
    let code = response.code?;
    if code != 0 {
        return Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            &format!("eSign rejected the status request with code {code}"),
        ));
    }
    let sign_flow_status = response.sign_flow_status.filter(|status| *status >= 0)?;
    Some(QueryAttempt::branch(
        "found",
        GetSignFlowStatusOutput {
            sign_flow_id: flow_id.to_owned(),
            sign_flow_status,
        },
        Receipt::default(),
        None,
    ))
}

fn valid_credential(value: &str, limit: usize) -> bool {
    !value.is_empty()
        && value.len() <= limit
        && value.bytes().all(|byte| (33..=126).contains(&byte))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetSignFlowStatusOutput> {
    QueryAttempt::branch(
        branch,
        GetSignFlowStatusOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "esign", "getSignFlowStatus", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetSignFlowStatusOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "esign", "getSignFlowStatus", message),
        delay,
    )
}
