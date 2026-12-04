// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, digest::DigestChallenge, generated_definitions, models::*, page};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp::*,
};
use std::{sync::Arc, time::SystemTime};
/// List one page of instances in the selected OceanBase Cloud project.
pub struct ListInstancesOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
}
impl ListInstancesOperation {
    /// Bind a clock and a source of fresh cryptographic 16-byte values for each request identifier or Digest nonce.
    pub fn with_request_sources(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
        nonce: impl Fn() -> Option<[u8; 16]> + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
            nonce: Arc::new(nonce),
        }
    }
}
impl Query for ListInstancesOperation {
    type Input = ListInstancesInput;
    type Output = ListInstancesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInstances::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let page = if input.page_number == 0 {
            1
        } else {
            input.page_number
        };
        let page_size = if input.page_size == 0 {
            10
        } else {
            input.page_size
        };
        if page < 1 || !(1..=100).contains(&page_size) {
            return failed("defect", FailureKind::Validation, "invalid page selection");
        }
        let keys = match self.client.credentials.resolve(call) {
            Ok(keys) => keys,
            Err(_) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials unavailable",
                );
            }
        };
        let public = keys.access_key_id.reveal();
        let private = keys.access_key_secret.reveal();
        let valid = |value: &str| {
            !value.is_empty() && value.len() <= 512 && value.bytes().all(|b| (33..127).contains(&b))
        };
        if !valid(public)
            || !valid(private)
            || keys.project_id.reveal().is_empty()
            || keys.project_id.reveal().len() > 128
            || !keys
                .project_id
                .reveal()
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_')
        {
            return failed("defect", FailureKind::Authentication, "invalid credentials");
        }
        let Some(mut id) = (self.nonce)() else {
            return failed(
                "defect",
                FailureKind::Availability,
                "request ID generation failed",
            );
        };
        id[6] = (id[6] & 15) | 64;
        id[8] = (id[8] & 63) | 128;
        let hex = hex::encode(id);
        let uuid = format!(
            "{}-{}-{}-{}-{}",
            &hex[..8],
            &hex[8..12],
            &hex[12..16],
            &hex[16..20],
            &hex[20..]
        );
        let path =
            format!("/api/v2/instances?pageNumber={page}&pageSize={page_size}&requestId={uuid}");
        let endpoint = format!("{}{path}", self.client.base_url);
        let request = ProviderHttpRequest::new("GET", &endpoint)
            .header("Accept", "application/json")
            .header("X-Ob-Project-Id", keys.project_id.reveal());
        let send = |r: &ProviderHttpRequest| self.client.http.send_traced(r);
        let mut response = match send(&request) {
            Ok(r) => r,
            Err(_) => return retry(FailureKind::Availability, "provider request failed", 0.0),
        };
        if response.status() == 401 {
            let Some(challenge) =
                DigestChallenge::parse(response.headers().get("WWW-Authenticate").unwrap_or(""))
            else {
                return failed(
                    "providerRejected",
                    FailureKind::Authentication,
                    "unsupported Digest challenge",
                );
            };
            drop(response);
            let Some(bytes) = (self.nonce)() else {
                return failed(
                    "defect",
                    FailureKind::Availability,
                    "Digest nonce generation failed",
                );
            };
            let uri = endpoint
                .split_once("://")
                .and_then(|(_, authority)| authority.find('/').map(|index| &authority[index..]))
                .expect("validated endpoint with resource path");
            let auth = challenge.authorization(public, private, uri, bytes);
            response = match send(&request.header("Authorization", auth)) {
                Ok(r) => r,
                Err(_) => return retry(FailureKind::Availability, "provider request failed", 0.0),
            };
        }
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        match response.status() {
            200 => {}
            429 => return retry(FailureKind::RateLimit, "provider rate limit", delay),
            408 | 500.. => {
                return retry(
                    FailureKind::Availability,
                    "provider temporarily unavailable",
                    delay,
                );
            }
            status => {
                return failed(
                    "providerRejected",
                    match status {
                        401 => FailureKind::Authentication,
                        403 => FailureKind::Authorization,
                        _ => FailureKind::ProviderRejection,
                    },
                    "provider rejected the request",
                );
            }
        }
        let bytes = match read_bounded_body(&mut response, self.client.max_response_bytes) {
            Ok(bytes) => bytes,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "provider response interrupted",
                    0.0,
                );
            }
        };
        let protocol = || {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "invalid provider page",
            )
        };
        let Ok(document) = page::Members::parse(&String::from_utf8_lossy(&bytes)) else {
            return protocol();
        };
        match document.success() {
            Ok(false) => {
                return failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "provider rejected instance query",
                );
            }
            Ok(true) => {}
            Err(_) => return protocol(),
        }
        match page::decode(&document, page, page_size, &keys) {
            Ok(value) => QueryAttempt::branch("listed", value, Receipt::default(), None),
            Err(()) => protocol(),
        }
    }
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListInstancesOutput> {
    QueryAttempt::branch(
        branch,
        ListInstancesOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "oceanbase", "listInstances", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListInstancesOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "oceanbase", "listInstances", message),
        delay,
    )
}
/// Bind the list Query to the named provider connection and its manifest Step policy.
pub fn new_list_instances_step<I>(
    config: QueryStepConfig<I, ListInstancesOperation>,
) -> Result<QueryStep<I, ListInstancesOperation>, ValidationError> {
    if config.connection.provider != "oceanbase" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
