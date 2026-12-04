// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*};
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use hmac::{Hmac, Mac};
use md5::{Digest, Md5};
use sha1::Sha1;
use std::{sync::Arc, time::SystemTime};

/// Query the provider for the storage usage.
pub struct GetServiceUsageOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl GetServiceUsageOperation {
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
    ) -> Result<Vec<u8>, Box<QueryAttempt<GetServiceUsageOutput>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Transport,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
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
                _ => retry(FailureKind::Transport, "Response interrupted", 0.0),
            })
        })?;
        if status != 200 {
            return Err(Box::new(failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "UPYUN rejected the usage query",
            )));
        }
        Ok(body)
    }
}
impl Query for GetServiceUsageOperation {
    type Input = GetServiceUsageInput;
    type Output = GetServiceUsageOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetServiceUsage::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if !credentials.operator.is_empty()
                    && credentials.operator.len() <= 128
                    && credentials
                        .operator
                        .bytes()
                        .all(|c| (33..=126).contains(&c) && c != b':')
                    && !credentials.password.reveal().is_empty() =>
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
        let date = httpdate::fmt_http_date((self.clock)());
        let url = &self.client.usage_url;
        let target = &url[url::Position::BeforePath..];
        let key = hex::encode(Md5::digest(credentials.password.reveal().as_bytes()));
        let mut signer =
            Hmac::<Sha1>::new_from_slice(key.as_bytes()).expect("HMAC accepts the MD5 hex key");
        signer.update(format!("GET&{target}&{date}").as_bytes());
        let signature = STANDARD.encode(signer.finalize().into_bytes());
        let request = providerhttp::ProviderHttpRequest::new("GET", url.as_str())
            .header("Date", date)
            .header(
                "Authorization",
                format!("UPYUN {}:{signature}", credentials.operator),
            );
        let body = match self.fetch(request) {
            Ok(body) => body,
            Err(outcome) => return *outcome,
        };
        match std::str::from_utf8(&body)
            .ok()
            .and_then(|s| s.trim().parse::<i64>().ok())
        {
            Some(bytes) if bytes >= 0 => QueryAttempt::branch(
                "read",
                GetServiceUsageOutput { bytes },
                Receipt::default(),
                None,
            ),
            _ => invalid(),
        }
    }
}
fn invalid() -> QueryAttempt<GetServiceUsageOutput> {
    failed(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid provider response",
    )
}
/// Bind the storage usage query to its manifest retry defaults and application branches.
pub fn new_get_service_usage_step<I>(
    config: QueryStepConfig<I, GetServiceUsageOperation>,
) -> Result<QueryStep<I, GetServiceUsageOperation>, ValidationError> {
    if config.connection.provider != "upyun" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetServiceUsageOutput> {
    QueryAttempt::branch(
        branch,
        GetServiceUsageOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "upyun", "getServiceUsage", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetServiceUsageOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "upyun", "getServiceUsage", message),
        delay,
    )
}
