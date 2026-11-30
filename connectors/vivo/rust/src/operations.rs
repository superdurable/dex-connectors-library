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

/// Query the provider for the published app version.
pub struct GetOnlineVersionOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl GetOnlineVersionOperation {
    /// Bind a clock used for signing each provider request.
    pub fn with_clock(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
        }
    }
    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<(Vec<u8>, f64), Box<QueryAttempt<GetOnlineVersionOutput>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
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
            _ => {
                return Err(Box::new(failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Provider rejected the request",
                )));
            }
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
        Ok((body, delay))
    }
}
impl Query for GetOnlineVersionOperation {
    type Input = GetOnlineVersionInput;
    type Output = GetOnlineVersionOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetOnlineVersion::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_package(&input.package_name) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid Android package name",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(credentials.account.reveal())
                    && valid_credential(credentials.secret.reveal()) =>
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
        let timestamp = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(elapsed) => elapsed.as_millis() as i128,
            Err(earlier) => -(earlier.duration().as_nanos().div_ceil(1_000_000) as i128),
        };
        let account = credentials.account.reveal();
        let business = serde_json::json!({"packageName": input.package_name});
        let message = format!("account={account}&bizParam={business}&timestamp={timestamp}");
        let mut hmac = Hmac::<Sha256>::new_from_slice(credentials.secret.reveal().as_bytes())
            .expect("HMAC accepts all key lengths");
        hmac.update(message.as_bytes());
        let payload = serde_json::json!({"account":account,"bizParam":business,"sign":hex::encode(hmac.finalize().into_bytes()),"timestamp":timestamp});
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://developer-api.vivo.com.cn/gateway/developer/app/publish/v1/get-online-version",
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json")
        .body(payload.to_string().into_bytes());
        let (body, _) = match self.fetch(request) {
            Ok(reply) => reply,
            Err(outcome) => return *outcome,
        };
        decode_version(&body, &input.package_name).unwrap_or_else(invalid)
    }
}
fn valid_credential(text: &str) -> bool {
    !text.is_empty()
        && text.len() <= 1024
        && text.trim() == text
        && !text.bytes().any(|b| b < 32 || b == 127)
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
fn envelope(body: &[u8]) -> Option<(i64, ProviderFields)> {
    let response: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    Some((
        field(&response, "code").ok()??,
        field(&response, "data").ok()?.unwrap_or_default(),
    ))
}
fn invalid() -> QueryAttempt<GetOnlineVersionOutput> {
    failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid provider response",
    )
}
fn valid_package(name: &str) -> bool {
    name.len() <= 255
        && name.contains('.')
        && name.split('.').all(|part| {
            part.as_bytes().first().is_some_and(u8::is_ascii_alphabetic)
                && part.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
        })
}
fn decode_version(body: &[u8], package: &str) -> Option<QueryAttempt<GetOnlineVersionOutput>> {
    let (code, data) = envelope(body)?;
    let package_name = field::<String>(&data, "packagename")
        .ok()?
        .unwrap_or_default();
    let version_name = field::<String>(&data, "versionname")
        .ok()?
        .unwrap_or_default();
    Some(match code {
        11001..=11004 => QueryAttempt::branch(
            "noData",
            GetOnlineVersionOutput {
                package_name: package.to_owned(),
                ..Default::default()
            },
            Receipt::default(),
            None,
        ),
        10003 | 10006 | 500 => retry(
            FailureKind::Availability,
            "Version lookup temporarily failed",
            0.0,
        ),
        0 => {
            if package_name != package || version_name.is_empty() {
                return None;
            }
            let raw = data.0.get("versioncode")?.get();
            let version_code = if raw.starts_with('"') {
                serde_json::from_str::<String>(raw)
                    .ok()?
                    .parse::<i64>()
                    .ok()?
            } else {
                serde_json::from_str::<i64>(raw).ok()?
            };
            if version_code <= 0 {
                return None;
            }
            QueryAttempt::branch(
                "found",
                GetOnlineVersionOutput {
                    package_name,
                    version_name,
                    version_code,
                },
                Receipt::default(),
                None,
            )
        }
        _ => failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Provider rejected version request",
        ),
    })
}
/// Bind the published app version query to its manifest retry defaults and application branches.
pub fn new_get_online_version_step<I>(
    config: QueryStepConfig<I, GetOnlineVersionOperation>,
) -> Result<QueryStep<I, GetOnlineVersionOperation>, ValidationError> {
    if config.connection.provider != "vivo" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetOnlineVersionOutput> {
    QueryAttempt::branch(
        branch,
        GetOnlineVersionOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "vivo", "getOnlineVersion", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetOnlineVersionOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "vivo", "getOnlineVersion", message),
        delay,
    )
}
