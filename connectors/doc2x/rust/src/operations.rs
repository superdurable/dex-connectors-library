// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the status of an existing PDF parsing task.
pub struct GetParseStatusOperation(pub(crate) Arc<Client>);
impl Query for GetParseStatusOperation {
    type Input = GetParseStatusInput;
    type Output = GetParseStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetParseStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "doc2x", "getParseStatus", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetParseStatusOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| QueryAttempt::retry(failure(kind, "Doc2X request failed"), delay);
        if input.uid.is_empty()
            || input.uid.len() > 256
            || input.uid.trim() != input.uid
            || input.uid.contains(['\r', '\n', '\0'])
        {
            return failed("defect", FailureKind::Validation, "Invalid Doc2X task uid");
        }
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("uid", &input.uid)
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let path = format!("/api/v2/parse/status?{query}");
        let mut response = match self.0.send(call, &path) {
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
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Doc2X rejected the lookup",
            );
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
        match decode(&body) {
            Some(ParseResponse::Rejected) => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Doc2X rejected the status query",
            ),
            Some(ParseResponse::Found(output)) => {
                QueryAttempt::branch("found", output, Receipt::default(), None)
            }
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            ),
        }
    }
}
/// Bind the getParseStatus Query to the provider connection and its branch targets.
pub fn new_get_parse_status_step<Input>(
    config: QueryStepConfig<Input, GetParseStatusOperation>,
) -> Result<QueryStep<Input, GetParseStatusOperation>, ValidationError> {
    if config.connection.provider != "doc2x" {
        return Err(ValidationError::new("Doc2X provider differs"));
    }
    QueryStep::new(config)
}

enum ParseResponse {
    Found(GetParseStatusOutput),
    Rejected,
}

fn decode(body: &[u8]) -> Option<ParseResponse> {
    let wire = serde_json::from_str::<Option<ProviderFields>>(&String::from_utf8_lossy(body))
        .ok()?
        .unwrap_or_default();
    let code = text(&wire, "code")?;
    let data = serde_json::from_str::<Option<ProviderFields>>(
        wire.0.get("data").map_or("null", |v| v.get()),
    )
    .ok()?
    .unwrap_or_default();
    let status = text(&data, "status")?;
    let progress =
        serde_json::from_str::<Option<i64>>(data.0.get("progress").map_or("null", |v| v.get()))
            .ok()?
            .unwrap_or_default();
    if code != "success" {
        return Some(ParseResponse::Rejected);
    }
    if !matches!(status.as_str(), "success" | "processing" | "failed")
        || !(0..=100).contains(&progress)
    {
        return None;
    }
    Some(ParseResponse::Found(GetParseStatusOutput {
        status,
        progress,
    }))
}

fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
