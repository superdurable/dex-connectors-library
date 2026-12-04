// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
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

/// Query the provider for the application information.
pub struct GetAccessClientOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
}
impl GetAccessClientOperation {
    /// Bind a clock and a fresh 16-byte nonce source for each signed request.
    pub fn with_signing_sources(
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
    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<AccessClientResult>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        match response.status() {
            200 => {}
            429 => {
                return Err(Box::new(retry(
                    FailureKind::RateLimit,
                    "Provider rate limit",
                    delay,
                )));
            }
            408 | 500.. => {
                return Err(Box::new(retry(
                    FailureKind::Availability,
                    "Provider unavailable",
                    delay,
                )));
            }
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes)
            .map_err(|error| {
            Box::new(match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                ),
                _ => retry(FailureKind::Availability, "Response interrupted", 0.0),
            })
        })?;
        if response.status() != 200 {
            let kind = match response.status() {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                400 | 404 | 412 => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                "Gowu rejected the request",
            )));
        }
        Ok(body)
    }
}
impl Query for GetAccessClientOperation {
    type Input = GetAccessClientInput;
    type Output = AccessClientResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAccessClient::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(&credentials.app_key, 128)
                    && valid_credential(credentials.app_secret.reveal(), 2048) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid connection credentials",
                );
            }
        };
        let Some(nonce_bytes) = (self.nonce)() else {
            return retry(
                FailureKind::Availability,
                "Gowu request nonce unavailable",
                0.0,
            );
        };
        let nonce = hex::encode(nonce_bytes);
        let seconds = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(duration) => i128::from(duration.as_secs()),
            Err(error) => {
                -i128::from(error.duration().as_secs())
                    - i128::from(error.duration().subsec_nanos() != 0)
            }
        };
        let canonical = format!(
            "OCP-SIGN-V2\n{seconds}\n{nonce}\nGET\n/v1/access-clients/me\n\ne3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\n"
        );
        let mut signer = Hmac::<Sha256>::new_from_slice(credentials.app_secret.reveal().as_bytes())
            .expect("HMAC accepts any key length");
        signer.update(canonical.as_bytes());
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}/v1/access-clients/me", self.client.base_url),
        )
        .header("Accept", "application/json")
        .header("X-App-Key", &credentials.app_key)
        .header("X-Sign-Version", "2")
        .header("X-Nonce", nonce)
        .header("X-Timestamp", seconds.to_string())
        .header("X-Signature", hex::encode(signer.finalize().into_bytes()));
        match self.fetch(request) {
            Ok(body) => decode_application(&body, &credentials.app_key).map_or_else(
                || {
                    failed(
                        "invalidResponse",
                        FailureKind::Protocol,
                        "Invalid Gowu application response",
                    )
                },
                |info| QueryAttempt::branch("found", info, Receipt::default(), None),
            ),
            Err(attempt) => *attempt,
        }
    }
}
fn valid_credential(text: &str, limit: usize) -> bool {
    !text.is_empty() && text.len() <= limit && text.trim() == text
}
fn field<T: serde::de::DeserializeOwned>(
    object: &ProviderFields,
    name: &str,
) -> Result<Option<T>, serde_json::Error> {
    match object.0.get(name) {
        None => Ok(None),
        Some(raw) => serde_json::from_str(raw.get()),
    }
}
fn decode_application(body: &[u8], app_key: &str) -> Option<AccessClientResult> {
    let fields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let key: String = field(&fields, "appkey").ok()??;
    let api_call_count: i64 = field(&fields, "apicallcount").ok()??;
    let remark: String = field(&fields, "remark").ok()?.unwrap_or_default();
    (key == app_key && api_call_count >= 0 && remark.len() <= 256).then_some(AccessClientResult {
        remark,
        api_call_count,
    })
}
/// Bind the application information query to its manifest retry defaults and application branches.
pub fn new_get_access_client_step<I>(
    config: QueryStepConfig<I, GetAccessClientOperation>,
) -> Result<QueryStep<I, GetAccessClientOperation>, ValidationError> {
    if config.connection.provider != "gowu" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<AccessClientResult> {
    QueryAttempt::branch(
        branch,
        AccessClientResult::default(),
        Receipt::default(),
        Some(Failure::new(kind, "gowu", "getAccessClient", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<AccessClientResult> {
    QueryAttempt::retry(
        Failure::new(kind, "gowu", "getAccessClient", message),
        delay,
    )
}
