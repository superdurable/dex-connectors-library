// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read the status of an existing note-save task.
pub struct GetNoteTaskStatusOperation(pub(crate) Arc<Client>);
impl Query for GetNoteTaskStatusOperation {
    type Input = GetNoteTaskStatusInput;
    type Output = GetNoteTaskStatusOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetNoteTaskStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "dedao", "getNoteTaskStatus", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetNoteTaskStatusOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| QueryAttempt::retry(failure(kind, "Dedao request failed"), delay);
        if input.task_id.is_empty()
            || input.task_id.len() > 128
            || !input
                .task_id
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'_' | b'-'))
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid Get Note task ID",
            );
        }
        let mut response = match self.0.send(call, &input.task_id) {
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
                "Dedao rejected the lookup",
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
        match decode(&body, &input.task_id) {
            Some(NoteTaskResponse::Rejected) => failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Dedao rejected the status query",
            ),
            Some(NoteTaskResponse::Found(output)) => {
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
/// Bind the getNoteTaskStatus Query to the provider connection and its branch targets.
pub fn new_get_note_task_status_step<Input>(
    config: QueryStepConfig<Input, GetNoteTaskStatusOperation>,
) -> Result<QueryStep<Input, GetNoteTaskStatusOperation>, ValidationError> {
    if config.connection.provider != "dedao" {
        return Err(ValidationError::new("Dedao provider differs"));
    }
    QueryStep::new(config)
}

enum NoteTaskResponse {
    Found(GetNoteTaskStatusOutput),
    Rejected,
}

fn decode(body: &[u8], task_id: &str) -> Option<NoteTaskResponse> {
    let wire = serde_json::from_str::<Option<ProviderFields>>(&String::from_utf8_lossy(body))
        .ok()?
        .unwrap_or_default();
    let success: bool = serde_json::from_str(wire.0.get("success")?.get()).ok()?;
    let data = serde_json::from_str::<Option<ProviderFields>>(
        wire.0.get("data").map_or("null", |v| v.get()),
    )
    .ok()?
    .unwrap_or_default();
    let status = text(&data, "status")?;
    let note_id = text(&data, "note_id")?;
    if !success {
        return Some(NoteTaskResponse::Rejected);
    }
    if !matches!(
        status.as_str(),
        "pending" | "processing" | "success" | "failed"
    ) || note_id.len() > 128
    {
        return None;
    }
    Some(NoteTaskResponse::Found(GetNoteTaskStatusOutput {
        task_id: task_id.to_owned(),
        status,
        note_id,
    }))
}

fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
