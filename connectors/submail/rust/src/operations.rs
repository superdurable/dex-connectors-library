// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::SubmailFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::collections::BTreeMap;
use std::{sync::Arc, time::SystemTime};

/// Read general and transactional SMS credit counts.
pub struct GetSMSBalanceOperation(pub(crate) Arc<Client>);

impl Query for GetSMSBalanceOperation {
    type Input = GetSMSBalanceInput;
    type Output = SMSBalance;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSMSBalance::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.0.credentials.resolve(call) {
            Ok(keys)
                if !keys.app_id.is_empty()
                    && keys.app_id.len() <= 128
                    && keys.app_id.bytes().all(|byte| (33..=126).contains(&byte))
                    && !keys.app_key.reveal().is_empty()
                    && !keys.app_key.reveal().contains(['\r', '\n']) =>
            {
                keys
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Submail credentials are unavailable or invalid",
                );
            }
        };
        let form = providerhttp::encode_query_values(&BTreeMap::from([
            ("appid".to_owned(), vec![credentials.app_id]),
            (
                "signature".to_owned(),
                vec![credentials.app_key.reveal().to_owned()],
            ),
        ]));
        let request = providerhttp::ProviderHttpRequest::new(
            "POST",
            format!("{}/balance/sms.json", self.0.base_url),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/x-www-form-urlencoded")
        .body(form.into_bytes());
        let mut response = match self.0.http.send_traced(&request) {
            Ok(v) => v,
            Err(_) => {
                return retry(
                    FailureKind::Transport,
                    "SUBMAIL balance request failed",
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
                        "Submail rate limited the request",
                        delay,
                    )
                } else {
                    retry(
                        FailureKind::Availability,
                        "SUBMAIL balance service is temporarily unavailable",
                        delay,
                    )
                };
            }
            _ => {}
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Submail response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Transport,
                    "Submail response was interrupted",
                    0.0,
                );
            }
        };
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "SUBMAIL rejected the balance request",
            );
        }
        decode_balance(&body)
    }
}
/// Bind the SMS balance query to its manifest retry defaults and application branches.
pub fn new_get_sms_balance_step<I>(
    config: QueryStepConfig<I, GetSMSBalanceOperation>,
) -> Result<QueryStep<I, GetSMSBalanceOperation>, ValidationError> {
    if config.connection.provider != "submail" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn decode_balance(body: &[u8]) -> QueryAttempt<SMSBalance> {
    let invalid = || {
        failed(
            "invalidResponse",
            FailureKind::Protocol,
            "SUBMAIL returned invalid balance data",
        )
    };
    let Ok(fields) = serde_json::from_slice::<SubmailFields>(body) else {
        return invalid();
    };
    let (Ok(status), Ok(general), Ok(transactional), Ok(_code)) = (
        fields.optional::<String>("status"),
        fields.optional::<String>("balance"),
        fields.optional::<String>("transactional_balance"),
        fields.optional::<String>("code"),
    ) else {
        return invalid();
    };
    match status.as_deref() {
        Some("error") => failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "SUBMAIL rejected the balance request",
        ),
        Some("success") => {
            let valid =
                |s: &String| (1..=30).contains(&s.len()) && s.bytes().all(|v| v.is_ascii_digit());
            let (Some(general_credits), Some(transactional_credits)) =
                (general.filter(valid), transactional.filter(valid))
            else {
                return invalid();
            };
            QueryAttempt::branch(
                "found",
                SMSBalance {
                    general_credits,
                    transactional_credits,
                },
                Receipt::default(),
                None,
            )
        }
        _ => invalid(),
    }
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<SMSBalance> {
    QueryAttempt::branch(
        branch,
        SMSBalance::default(),
        Receipt::default(),
        Some(Failure::new(kind, "submail", "getSMSBalance", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<SMSBalance> {
    QueryAttempt::retry(
        Failure::new(kind, "submail", "getSMSBalance", message),
        delay,
    )
}
