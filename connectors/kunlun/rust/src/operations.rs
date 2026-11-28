// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the status of an existing generation task.
pub struct GetTaskStatusOperation(pub(crate) Arc<Client>);
impl Query for GetTaskStatusOperation {
    type Input = GetTaskStatusInput;
    type Output = GetTaskStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTaskStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "kunlun", "getTaskStatus", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetTaskStatusOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Mureka request failed"), delay);
        if input.task_id.is_empty()
            || input.task_id.len() > 128
            || !input
                .task_id
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
        {
            return failed("defect", FailureKind::Validation, "Invalid task identifier");
        }
        let path = format!("/v1/song/query/{}", input.task_id);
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
            let is_quota =
                providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes)
                    .ok()
                    .and_then(|body| {
                        let fields: ProviderFields =
                            serde_json::from_str(&String::from_utf8_lossy(&body)).ok()?;
                        let error: ProviderFields =
                            serde_json::from_str(fields.0.get("error")?.get()).ok()?;
                        text(&error, "message")
                    })
                    .is_some_and(|message| {
                        message
                            .to_ascii_lowercase()
                            .contains("exceeded your current quota")
                    });
            if is_quota {
                return retry(FailureKind::QuotaExhausted, delay);
            }

            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status == 404 {
            return failed("notFound", FailureKind::NotFound, "Task was not found");
        }
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Mureka rejected the lookup",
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
        match decode(&body, input) {
            Some(output) => QueryAttempt::branch("found", output, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid provider response",
            ),
        }
    }
}
/// Bind the getTaskStatus Query to the provider connection and its branch targets.
pub fn new_get_task_status_step<Input>(
    config: QueryStepConfig<Input, GetTaskStatusOperation>,
) -> Result<QueryStep<Input, GetTaskStatusOperation>, ValidationError> {
    if config.connection.provider != "kunlun" {
        return Err(ValidationError::new("Mureka provider differs"));
    }
    QueryStep::new(config)
}

fn decode(body: &[u8], input: &GetTaskStatusInput) -> Option<GetTaskStatusOutput> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let task_id = text(&wire, "id")?;
    let state = text(&wire, "status")?;
    if task_id != input.task_id
        || !matches!(
            state.as_str(),
            "preparing"
                | "queued"
                | "running"
                | "streaming"
                | "reviewing"
                | "succeeded"
                | "failed"
                | "timeouted"
                | "cancelled"
        )
    {
        return None;
    }
    Some(GetTaskStatusOutput {
        task_id,
        status: state,
        model: text(&wire, "model")?,
    })
}

fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
