// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions,
    operations::{definite_refusal, http_failure_kind, retry_delay, valid_id},
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::{
    collections::BTreeMap,
    sync::Arc,
    time::{Duration, Instant},
};

/// Identifies the task to close.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CloseTaskInput {
    /// Immutable Todoist task ID.
    pub task_id: String,
}
/// Identifies the task Todoist confirmed as closed.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ClosedTask {
    /// Task ID supplied to the operation.
    pub task_id: String,
}
/// Changes a task's status using the Todoist close operation.
pub struct CloseTaskOperation(pub(crate) Arc<Client>);
impl Mutation for CloseTaskOperation {
    type Input = CloseTaskInput;
    type Output = ClosedTask;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CloseTask::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_id(&input.task_id) {
            return StatusError::defect(FailureKind::Validation).attempt("closeTask");
        }
        let command = [CloseCommand {
            kind: "item_close",
            uuid: call.id.as_str(),
            args: TaskArgument { id: &input.task_id },
        }];
        let Ok(command) = serde_json::to_string(&command) else {
            return StatusError::defect(FailureKind::LocalDefect).attempt("closeTask");
        };
        let body = form_urlencoded::Serializer::new(String::new())
            .append_pair("commands", &command)
            .finish()
            .into_bytes();
        let result = self
            .0
            .post_task_status(call, "/sync", "application/x-www-form-urlencoded", body)
            .and_then(|bytes| confirm_close(&bytes, call.id.as_str()));
        match result {
            Ok(()) => MutationAttempt::branch(
                "closed",
                ClosedTask {
                    task_id: input.task_id.clone(),
                },
                Receipt {
                    call_id: call.id.clone(),
                    idempotency_key: call.idempotency_key.clone(),
                    provider: "todoist".into(),
                    provider_object_id: input.task_id.clone(),
                    observed_at: dex_connectors_sdk::Rfc3339NanoTimestamp::now_utc(),
                    ..Default::default()
                },
                None,
            ),
            Err(error) => error.attempt("closeTask"),
        }
    }
}
/// Bind the closeTask Mutation to its connection and typed Step branches.
pub fn new_close_task_step<I>(
    config: MutationStepConfig<I, CloseTaskOperation>,
) -> Result<MutationStep<I, CloseTaskOperation>, ValidationError> {
    if config.connection.provider != "todoist" {
        return Err(ValidationError::new("Todoist provider differs"));
    }
    MutationStep::new(config)
}

/// Identifies the task to reopen.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReopenTaskInput {
    /// Immutable Todoist task ID.
    pub task_id: String,
}
/// Identifies the task Todoist confirmed as reopened.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReopenedTask {
    /// Task ID supplied to the operation.
    pub task_id: String,
}
/// Changes a task's status using the Todoist reopen operation.
pub struct ReopenTaskOperation(pub(crate) Arc<Client>);
impl Mutation for ReopenTaskOperation {
    type Input = ReopenTaskInput;
    type Output = ReopenedTask;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::ReopenTask::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_id(&input.task_id) {
            return StatusError::defect(FailureKind::Validation).attempt("reopenTask");
        }
        match self.0.post_task_status(
            call,
            &format!("/tasks/{}/reopen", input.task_id),
            "application/json",
            Vec::new(),
        ) {
            Ok(_) => MutationAttempt::branch(
                "reopened",
                ReopenedTask {
                    task_id: input.task_id.clone(),
                },
                Receipt::default(),
                None,
            ),
            Err(error) => error.attempt("reopenTask"),
        }
    }
}
/// Bind the reopenTask Mutation to its connection and typed Step branches.
pub fn new_reopen_task_step<I>(
    config: MutationStepConfig<I, ReopenTaskOperation>,
) -> Result<MutationStep<I, ReopenTaskOperation>, ValidationError> {
    if config.connection.provider != "todoist" {
        return Err(ValidationError::new("Todoist provider differs"));
    }
    MutationStep::new(config)
}
#[derive(Serialize)]
struct CloseCommand<'a> {
    #[serde(rename = "type")]
    kind: &'a str,
    uuid: &'a str,
    args: TaskArgument<'a>,
}
#[derive(Serialize)]
struct TaskArgument<'a> {
    id: &'a str,
}

enum StatusError {
    Branch(&'static str, FailureKind),
    Retry(FailureKind, f64),
}
impl StatusError {
    fn defect(kind: FailureKind) -> Self {
        Self::Branch("defect", kind)
    }
    fn protocol() -> Self {
        Self::Retry(FailureKind::Protocol, 0.0)
    }
    fn attempt<T: Default>(self, operation: &str) -> MutationAttempt<T> {
        match self {
            Self::Branch(branch, kind) => MutationAttempt::branch(
                branch,
                T::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "todoist",
                    operation,
                    match branch {
                        "defect" => "Invalid Todoist input or credentials",
                        "notFound" => "Todoist found no task with that ID",
                        _ => "Todoist rejected the status change",
                    },
                )),
            ),
            Self::Retry(kind, delay) => MutationAttempt::retry(
                Failure::new(
                    kind,
                    "todoist",
                    operation,
                    "Todoist did not confirm the requested task status",
                ),
                delay,
            ),
        }
    }
}
impl Client {
    fn post_task_status(
        &self,
        call: &Call<'_>,
        path: &str,
        content_type: &str,
        body: Vec<u8>,
    ) -> Result<Vec<u8>, StatusError> {
        let deadline = Instant::now() + Duration::from_secs(25);
        let credentials = self.resolve_credentials(call).map_err(|kind| match kind {
            FailureKind::Authentication => StatusError::defect(kind),
            _ => StatusError::Retry(kind, 0.0),
        })?;
        let mut response = self
            .send_with_credentials(
                "POST",
                path,
                Some((content_type, body)),
                &credentials,
                deadline,
            )
            .map_err(|kind| StatusError::Retry(kind, 0.0))?;
        let status = response.status();
        if !(200..300).contains(&status) {
            let kind = http_failure_kind(status);
            if definite_refusal(status)
                && providerhttp::read_bounded_body(
                    &mut response,
                    providerhttp::MAX_ERROR_BODY_BYTES,
                )
                .ok()
                .is_some_and(|body| confirmed_refusal(&body))
            {
                return Err(StatusError::Branch(
                    if status == 404 {
                        "notFound"
                    } else {
                        "providerRejected"
                    },
                    kind,
                ));
            }
            return Err(StatusError::Retry(kind, retry_delay(&response)));
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => {
                    StatusError::Retry(FailureKind::ResponseTooLarge, 0.0)
                }
                _ => StatusError::protocol(),
            })?;
        let token = credentials.api_token.reveal().as_bytes();
        if bytes.windows(token.len()).any(|window| window == token) {
            return Err(StatusError::protocol());
        }
        Ok(bytes)
    }
}
fn default_field<T: serde::de::DeserializeOwned + Default>(
    wire: &ProviderFields,
    key: &str,
) -> Option<T> {
    match wire.0.get(key) {
        None => Some(T::default()),
        Some(raw) => serde_json::from_str::<Option<T>>(raw.get())
            .ok()
            .map(Option::unwrap_or_default),
    }
}
fn confirmed_refusal(bytes: &[u8]) -> bool {
    let Ok(wire) = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(bytes)) else {
        return false;
    };
    matches!((default_field::<String>(&wire,"error"),default_field::<String>(&wire,"error_code"),default_field::<String>(&wire,"id")),(Some(error),Some(code),Some(id)) if id.is_empty() && (!error.is_empty() || !code.is_empty()))
}
fn confirm_close(bytes: &[u8], call_id: &str) -> Result<(), StatusError> {
    let response: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(bytes))
        .map_err(|_| StatusError::protocol())?;
    let status: BTreeMap<String, Box<RawValue>> = response
        .value("sync_status")
        .ok_or_else(StatusError::protocol)?;
    let command = status.get(call_id).ok_or_else(StatusError::protocol)?;
    if command.get() == r#""ok""# {
        return Ok(());
    }
    let wire: ProviderFields =
        serde_json::from_str(command.get()).map_err(|_| StatusError::protocol())?;
    let status_code: i64 = default_field(&wire, "http_code").ok_or_else(StatusError::protocol)?;
    let error: String = default_field(&wire, "error").ok_or_else(StatusError::protocol)?;
    let code: String = default_field(&wire, "error_code").ok_or_else(StatusError::protocol)?;
    if status_code == 404
        || error.eq_ignore_ascii_case("ITEM_NOT_FOUND")
        || code.eq_ignore_ascii_case("ITEM_NOT_FOUND")
    {
        return Err(StatusError::Branch("notFound", FailureKind::NotFound));
    }
    if matches!(status_code, 400 | 401 | 403) && (!error.is_empty() || !code.is_empty()) {
        return Err(StatusError::Branch(
            "providerRejected",
            FailureKind::ProviderRejection,
        ));
    }
    Err(StatusError::protocol())
}
