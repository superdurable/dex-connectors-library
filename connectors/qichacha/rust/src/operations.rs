// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read mainland enterprise registration details.
pub struct GetEnterpriseBasicDetailsOperation(pub(crate) Arc<Client>);
impl Query for GetEnterpriseBasicDetailsOperation {
    type Input = GetEnterpriseBasicDetailsInput;
    type Output = GetEnterpriseBasicDetailsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEnterpriseBasicDetails::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure =
            |kind, message| Failure::new(kind, "qichacha", "getEnterpriseBasicDetails", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetEnterpriseBasicDetailsOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Qichacha request failed"), delay);
        if input.keyword.is_empty()
            || input.keyword.trim() != input.keyword
            || input.keyword.len() > 1000
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid enterprise keyword",
            );
        }
        let keys = match self.0.signing_credentials(call) {
            Ok(keys) => keys,
            Err(kind) => return failed("defect", kind, "Connection credentials unavailable"),
        };
        let mut response = match self.0.lookup(&input.keyword, &keys) {
            Ok(response) => response,
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        let rejected = || {
            failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Qichacha rejected the enterprise lookup",
            )
        };
        let invalid = || {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Qichacha enterprise record",
            )
        };
        if status != 200 {
            return rejected();
        }
        let Some((status, record)) = decode(&body) else {
            return invalid();
        };
        if status.is_empty() {
            return invalid();
        }
        if status != "200" {
            return rejected();
        }
        let Some((entity_type, output)) = record else {
            return invalid();
        };
        if output.name.is_empty()
            || output.registration_status.is_empty()
            || output.name.len() > 1000
            || output.registration_status.len() > 100
            || output.credit_code.len() > 50
        {
            return invalid();
        }
        if !matches!(
            entity_type.as_str(),
            "0" | "1" | "4" | "7" | "9" | "10" | "11"
        ) {
            return rejected();
        }
        if [
            &output.name,
            &output.registration_status,
            &output.credit_code,
        ]
        .iter()
        .any(|value| {
            value.contains(keys.app_key.reveal()) || value.contains(keys.secret_key.reveal())
        }) {
            return invalid();
        }
        QueryAttempt::branch("fetched", output, Receipt::default(), None)
    }
}
/// Bind the getEnterpriseBasicDetails Query to the provider connection and its branch targets.
pub fn new_get_enterprise_basic_details_step<Input>(
    config: QueryStepConfig<Input, GetEnterpriseBasicDetailsOperation>,
) -> Result<QueryStep<Input, GetEnterpriseBasicDetailsOperation>, ValidationError> {
    if config.connection.provider != "qichacha" {
        return Err(ValidationError::new("Qichacha provider differs"));
    }
    QueryStep::new(config)
}

type EnterpriseRecord = (String, GetEnterpriseBasicDetailsOutput);
fn decode(body: &[u8]) -> Option<(String, Option<EnterpriseRecord>)> {
    let fields: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let status = text(&fields, "status")?;
    let result = match fields.0.get("result").map(|r| r.get()) {
        None | Some("null") => None,
        Some(value) => {
            let row: ProviderFields = serde_json::from_str(value).ok()?;
            Some((
                text(&row, "enttype")?,
                GetEnterpriseBasicDetailsOutput {
                    name: text(&row, "name")?,
                    credit_code: text(&row, "creditcode")?,
                    registration_status: text(&row, "status")?,
                },
            ))
        }
    };
    Some((status, result))
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
