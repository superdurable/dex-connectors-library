// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ShixisengFields};
use base64::Engine;
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the public Shixiseng industry taxonomy.
pub struct ListIndustriesOperation(pub(crate) Arc<Client>);

impl Query for ListIndustriesOperation {
    type Input = ListIndustriesInput;
    type Output = ListIndustriesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListIndustries::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.0.credentials.resolve(call) {
            Ok(keys)
                if valid_credential(keys.app_id.reveal())
                    && valid_credential(keys.app_secret.reveal()) =>
            {
                keys
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Shixiseng credentials are unavailable or invalid",
                );
            }
        };
        let timestamp = match (self.0.clock)().duration_since(std::time::UNIX_EPOCH) {
            Ok(elapsed) => i128::from(elapsed.as_secs()),
            Err(before) => -(before.duration().as_nanos().div_ceil(1_000_000_000) as i128),
        };
        let signature = format!(
            "{:X}",
            md5::compute(format!(
                "{}{}{timestamp}",
                credentials.app_id.reveal(),
                credentials.app_secret.reveal()
            ))
        );
        let authorization = base64::engine::general_purpose::STANDARD
            .encode(format!("{}:{timestamp}", credentials.app_id.reveal()));
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("https://open.shixiseng.com/industry/list?sign={signature}"),
        )
        .header("Authorization", &authorization)
        .header("Accept", "text/html");
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Shixiseng industry request failed",
                    0.0,
                );
            }
        };
        let status = response.status();
        match status {
            408 | 429 | 500.. => {
                let delay = providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                );
                return if status == 429 {
                    retry(
                        FailureKind::RateLimit,
                        "Shixiseng rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "Shixiseng industry service is temporarily unavailable",
                        delay,
                    )
                };
            }
            _ => {}
        }
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Shixiseng rejected the industry request",
            );
        }
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Shixiseng response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "Shixiseng response was interrupted",
                    0.0,
                );
            }
        };
        decode_industries(
            &body,
            delay,
            &[
                credentials.app_id.reveal(),
                credentials.app_secret.reveal(),
                signature.as_str(),
                authorization.as_str(),
            ],
        )
    }
}
/// Bind the industry query to its manifest retry defaults and application branches.
pub fn new_list_industries_step<I>(
    config: QueryStepConfig<I, ListIndustriesOperation>,
) -> Result<QueryStep<I, ListIndustriesOperation>, ValidationError> {
    if config.connection.provider != "shixiseng" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_industries(
    body: &[u8],
    delay: f64,
    private_values: &[&str],
) -> QueryAttempt<ListIndustriesOutput> {
    let invalid = || {
        failed(
            "invalidResponse",
            FailureKind::Protocol,
            "Shixiseng returned invalid industry data",
        )
    };
    let Ok(fields) = serde_json::from_str::<ShixisengFields>(&String::from_utf8_lossy(body)) else {
        return invalid();
    };
    match fields.optional::<i64>("code") {
        Ok(Some(100)) => {}
        Ok(Some(300)) => {
            return retry(
                FailureKind::Availability,
                "Shixiseng reported an internal failure",
                delay,
            );
        }
        Ok(Some(_)) => {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Shixiseng rejected the industry request",
            );
        }
        _ => return invalid(),
    }
    let Ok(Some(message)) = fields.optional::<ShixisengFields>("msg") else {
        return invalid();
    };
    let Ok(Some(industries)) = message.optional::<Vec<String>>("industry_list") else {
        return invalid();
    };
    if !(1..=256).contains(&industries.len())
        || industries.iter().any(|s| {
            s.is_empty()
                || s.len() > 256
                || s.trim() != s
                || private_values.iter().any(|private| s.contains(private))
        })
    {
        return invalid();
    }
    QueryAttempt::branch(
        "found",
        ListIndustriesOutput { industries },
        Receipt::default(),
        None,
    )
}
fn valid_credential(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 1024
        && value.trim() == value
        && !value.bytes().any(|byte| byte < 32 || byte == 127)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListIndustriesOutput> {
    QueryAttempt::branch(
        branch,
        ListIndustriesOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "shixiseng", "listIndustries", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListIndustriesOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "shixiseng", "listIndustries", message),
        delay,
    )
}
