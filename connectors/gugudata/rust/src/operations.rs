// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Segment Chinese text into comma-separated words.
pub struct SegmentTextOperation(pub(crate) Arc<Client>);
impl Query for SegmentTextOperation {
    type Input = SegmentTextInput;
    type Output = SegmentTextOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SegmentText::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "gugudata", "segmentText", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                SegmentTextOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "GuGuData request failed"), delay);
        if input.text.trim().is_empty() || input.text.encode_utf16().count() > 2000 {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid segmentation text",
            );
        }
        let query = form_urlencoded::Serializer::new(String::new())
            .append_pair("text", &input.text)
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let path = format!("/text/segment?{query}");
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
                "GuGuData rejected the lookup",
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
            Some(ProviderResult::Found(output)) => {
                QueryAttempt::branch("segmented", output, Receipt::default(), None)
            }
            Some(ProviderResult::Rejected(kind)) => {
                failed("providerRejected", kind, "Provider rejected the request")
            }
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            ),
        }
    }
}
/// Bind the segmentText Query to the provider connection and its branch targets.
pub fn new_segment_text_step<Input>(
    config: QueryStepConfig<Input, SegmentTextOperation>,
) -> Result<QueryStep<Input, SegmentTextOperation>, ValidationError> {
    if config.connection.provider != "gugudata" {
        return Err(ValidationError::new("GuGuData provider differs"));
    }
    QueryStep::new(config)
}

enum ProviderResult {
    Found(SegmentTextOutput),
    Rejected(FailureKind),
}

fn decode(body: &[u8]) -> Option<ProviderResult> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let status = record(&wire, "datastatus")??;
    let code: i64 = serde_json::from_str(status.0.get("statuscode")?.get()).ok()?;
    let data = record(&wire, "data")?;
    let segmented = match &data {
        Some(row) => text(row, "segmentarytext")?,
        None => String::new(),
    };
    if code != 100 {
        return Some(ProviderResult::Rejected(FailureKind::ProviderRejection));
    }
    data?;
    Some(ProviderResult::Found(SegmentTextOutput {
        segmented_text: segmented,
    }))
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
