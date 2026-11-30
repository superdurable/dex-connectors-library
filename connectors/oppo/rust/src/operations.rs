// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use sha2::{Digest, Sha256};
use std::{
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Query the provider for the daily push quota.
pub struct GetPushQuotaOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl GetPushQuotaOperation {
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
    ) -> Result<(Vec<u8>, f64), Box<QueryAttempt<GetPushQuotaOutput>>> {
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
impl Query for GetPushQuotaOperation {
    type Input = GetPushQuotaInput;
    type Output = GetPushQuotaOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPushQuota::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(credentials.app_key.reveal())
                    && valid_credential(credentials.master_secret.reveal()) =>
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
        let app_key = credentials.app_key.reveal();
        let signature = hex::encode(Sha256::digest(format!(
            "{app_key}{timestamp}{}",
            credentials.master_secret.reveal()
        )));
        let form = form_urlencoded::Serializer::new(String::new())
            .append_pair("app_key", app_key)
            .append_pair("sign", &signature)
            .append_pair("timestamp", &timestamp.to_string())
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            "https://api.push.oppomobile.com/server/v1/auth",
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/x-www-form-urlencoded")
        .body(form.into_bytes());
        let (body, delay) = match self.fetch(request) {
            Ok(reply) => reply,
            Err(outcome) => return *outcome,
        };
        let Some((code, data)) = envelope(&body) else {
            return invalid();
        };
        let Ok(token) = field::<String>(&data, "auth_token") else {
            return invalid();
        };
        if code != 0 {
            return classify(code, delay);
        }
        let Some(token) = token.filter(|s| valid_credential(s)) else {
            return invalid();
        };
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            "https://feedback.push.oppomobile.com/server/v1/feedback/fetch_push_permit",
        )
        .header("Accept", "application/json")
        .header("Auth_token", token);
        let (body, delay) = match self.fetch(request) {
            Ok(reply) => reply,
            Err(outcome) => return *outcome,
        };
        decode_quota(&body, delay).unwrap_or_else(invalid)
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
fn invalid() -> QueryAttempt<GetPushQuotaOutput> {
    failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid provider response",
    )
}
fn classify(code: i64, delay: f64) -> QueryAttempt<GetPushQuotaOutput> {
    match code {
        -2 | 13 => retry(FailureKind::RateLimit, "Provider rate limit", delay),
        -1 => retry(FailureKind::Availability, "Provider unavailable", delay),
        _ => failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "Provider rejected the request",
        ),
    }
}
fn decode_quota(body: &[u8], delay: f64) -> Option<QueryAttempt<GetPushQuotaOutput>> {
    let (code, data) = envelope(body)?;
    let total_count = field::<i64>(&data, "total_count").ok()?;
    let push_count = field::<i64>(&data, "push_count").ok()?;
    let remain_count = field::<i64>(&data, "remain_count").ok()?;
    if code != 0 {
        return Some(classify(code, delay));
    }
    let (total_count, push_count, remain_count) = (total_count?, push_count?, remain_count?);
    if total_count < 0
        || push_count < 0
        || remain_count < 0
        || push_count > total_count - remain_count
    {
        return None;
    }
    Some(QueryAttempt::branch(
        "found",
        GetPushQuotaOutput {
            total_count,
            push_count,
            remain_count,
        },
        Receipt::default(),
        None,
    ))
}
/// Bind the daily push quota query to its manifest retry defaults and application branches.
pub fn new_get_push_quota_step<I>(
    config: QueryStepConfig<I, GetPushQuotaOperation>,
) -> Result<QueryStep<I, GetPushQuotaOperation>, ValidationError> {
    if config.connection.provider != "oppo" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetPushQuotaOutput> {
    QueryAttempt::branch(
        branch,
        GetPushQuotaOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "oppo", "getPushQuota", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetPushQuotaOutput> {
    QueryAttempt::retry(Failure::new(kind, "oppo", "getPushQuota", message), delay)
}
