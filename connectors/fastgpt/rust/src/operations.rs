// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read metadata for a FastGPT knowledge base.
pub struct GetDatasetDetailsOperation(pub(crate) Arc<Client>);
impl Query for GetDatasetDetailsOperation {
    type Input = GetDatasetDetailsInput;
    type Output = GetDatasetDetailsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDatasetDetails::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "fastgpt", "getDatasetDetails", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetDatasetDetailsOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "FastGPT request failed"), delay);
        let key = match self.0.resolve_key(call) {
            Ok(key) => key,
            Err(kind) => return failed("defect", kind, "Connection credentials unavailable"),
        };
        if input.id.is_empty()
            || input.id.len() > 128
            || input.id.trim() != input.id
            || input.id.contains(['/', '?', '#', '&'])
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid knowledge base ID",
            );
        }
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("id", &input.id)
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let path = format!("/api/core/dataset/detail?{query}");
        let mut response = match self.0.send(&key, &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials unavailable",
                );
            }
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
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "FastGPT rejected the lookup",
            );
        }
        match decode(&body, &input.id) {
            Some(ProviderResult::Found(output)) => {
                QueryAttempt::branch("found", output, Receipt::default(), None)
            }
            Some(ProviderResult::Rejected(kind)) => {
                failed("providerRejected", kind, "Provider rejected the request")
            }
            Some(ProviderResult::Retry(kind)) => retry(kind, delay),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            ),
        }
    }
}
/// Bind the getDatasetDetails Query to the provider connection and its branch targets.
pub fn new_get_dataset_details_step<Input>(
    config: QueryStepConfig<Input, GetDatasetDetailsOperation>,
) -> Result<QueryStep<Input, GetDatasetDetailsOperation>, ValidationError> {
    if config.connection.provider != "fastgpt" {
        return Err(ValidationError::new("FastGPT provider differs"));
    }
    QueryStep::new(config)
}

enum ProviderResult {
    Found(GetDatasetDetailsOutput),
    Rejected(FailureKind),
    Retry(FailureKind),
}

fn decode(body: &[u8], requested: &str) -> Option<ProviderResult> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code: i64 = serde_json::from_str(wire.0.get("code")?.get()).ok()?;
    let data = record(&wire, "data")?.unwrap_or_default();
    let id = text(&data, "_id")?;
    let name = text(&data, "name")?;
    let kind = text(&data, "type")?;
    let status = text(&data, "status")?;
    match code {
        429 => Some(ProviderResult::Retry(FailureKind::RateLimit)),
        500.. => Some(ProviderResult::Retry(FailureKind::Availability)),
        200 if id == requested
            && (1..=512).contains(&name.len())
            && (1..=128).contains(&kind.len())
            && (1..=128).contains(&status.len()) =>
        {
            Some(ProviderResult::Found(GetDatasetDetailsOutput {
                id,
                name,
                r#type: kind,
                status,
            }))
        }
        200 => None,
        401 => Some(ProviderResult::Rejected(FailureKind::Authentication)),
        403 => Some(ProviderResult::Rejected(FailureKind::Authorization)),
        _ => Some(ProviderResult::Rejected(FailureKind::ProviderRejection)),
    }
}

fn record(fields: &ProviderFields, key: &str) -> Option<Option<ProviderFields>> {
    serde_json::from_str(fields.0.get(key).map_or("null", |v| v.get())).ok()
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
