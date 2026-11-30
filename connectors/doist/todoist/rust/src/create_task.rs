// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, Task, encode_task_fields, generated_definitions,
    operations::{decode_task, definite_refusal, http_failure_kind, retry_delay, valid_id},
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
    providerhttp::{self, ProviderHttpResponse},
    singledispatch::{DecisionKind, Fence},
};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::{
    sync::Arc,
    time::{Duration, Instant},
};
use uuid::Uuid;

/// Fields for one new task. Omitting the project selects the account's Inbox.
#[derive(Clone, Default, Debug, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTaskInput {
    /// Non-blank task title.
    pub content: String,
    /// Optional task description.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// Optional immutable Todoist project ID.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub project_id: String,
}
impl CreateTaskInput {
    fn payload(&self) -> Option<Vec<u8>> {
        if self.content.trim().is_empty()
            || (!self.project_id.is_empty() && !valid_id(&self.project_id))
            || self.content.len().saturating_add(self.description.len()) > 1 << 20
        {
            return None;
        }
        let mut fields = std::collections::BTreeMap::from([("content", &self.content)]);
        if !self.description.is_empty() {
            fields.insert("description", &self.description);
        }
        if !self.project_id.is_empty() {
            fields.insert("project_id", &self.project_id);
        }
        encode_task_fields(&fields)
    }
}
/// Creates a task, checkpoints its accepted ID, and reads back by ID across retries.
pub struct CreateTaskOperation(pub(crate) Arc<Client>);
impl Mutation for CreateTaskOperation {
    type Input = CreateTaskInput;
    type Output = Task;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateTask::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        let digest = Sha256::digest(format!("todoist/createTask/{}", id.as_str()));
        let mut bytes = [0; 16];
        bytes.copy_from_slice(&digest[..16]);
        bytes[6] = (bytes[6] & 15) | 0x50;
        bytes[8] = (bytes[8] & 63) | 0x80;
        IdempotencyKey::new(Uuid::from_bytes(bytes).to_string())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Task> {
        let Some(payload) = input.payload() else {
            return reject("defect", FailureKind::Validation);
        };
        let key = call.idempotency_key.as_str();
        if !Uuid::try_parse(key).is_ok_and(|id| id.to_string() == key) {
            return reject("defect", FailureKind::Validation);
        }
        let Ok(fence) = Fence::new(call, Duration::from_secs(30), call.max_sends()) else {
            return retry(FailureKind::Availability, 0.0);
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(FailureKind::Availability, 0.0);
        }
        let accepted = decision
            .marker
            .as_ref()
            .map_or("", |marker| marker.provider_id.as_str());
        if accepted.is_empty() && decision.kind == DecisionKind::ReadBackRequired {
            return uncertain(FailureKind::Transport);
        }
        let started = Instant::now();
        let deadline = started + Duration::from_secs(25);
        let credentials = match self.0.resolve_credentials(call) {
            Ok(value) => value,
            Err(kind) => {
                if !accepted.is_empty() {
                    return if kind == FailureKind::Authentication {
                        uncertain(FailureKind::Protocol)
                    } else {
                        retry(kind, 0.0)
                    };
                }
                if decision.kind == DecisionKind::SendAllowed
                    && decision.prior_send_upper_bound == 0
                    && fence.record_not_sent().is_err()
                {
                    return retry(FailureKind::Availability, 0.0);
                }
                return if kind != FailureKind::Authentication {
                    retry(kind, 0.0)
                } else if decision.prior_send_upper_bound > 0 {
                    uncertain(kind)
                } else {
                    reject("defect", kind)
                };
            }
        };
        if !accepted.is_empty() {
            return self.read_created(&credentials, accepted, true, deadline);
        }
        let token = credentials.api_token.reveal();
        let request = self
            .0
            .task_request("POST", "/tasks", token)
            .header("Content-Type", "application/json")
            .header("X-Request-Id", key)
            .body(payload);
        let dispatched = fence.dispatch(|window| {
            let write_deadline = window.min(started + Duration::from_millis(17_500));
            if write_deadline.saturating_duration_since(Instant::now()) < Duration::from_secs(3) {
                return Err((FailureKind::Availability, true));
            }
            self.0
                .http
                .send_traced_before(&request, write_deadline)
                .map_err(|error| (FailureKind::Transport, error.is_provably_not_sent()))
        });
        let Ok(response) = dispatched else {
            return retry(FailureKind::Availability, 0.0);
        };
        let (kind, unsent, delay, status) = match response {
            Ok(mut response) if (200..300).contains(&response.status()) => {
                let wire = match self.task_fields(&mut response, token) {
                    Ok(wire) => wire,
                    Err((kind, _)) => return uncertain(kind),
                };
                if let Some(task) = decode_task(&wire) {
                    // A complete response confirms creation even when the identity checkpoint fails.
                    let _ = fence.record_provider_id(&task.id);
                    return created(task);
                }
                let Some(id) = wire.value::<String>("id").filter(|id| valid_id(id)) else {
                    return uncertain(FailureKind::Protocol);
                };
                return self.read_created(
                    &credentials,
                    &id,
                    fence.record_provider_id(&id).is_ok(),
                    deadline,
                );
            }
            Ok(response) => (
                http_failure_kind(response.status()),
                false,
                retry_delay(&response),
                response.status(),
            ),
            Err((kind, unsent)) => (kind, unsent, 0.0, 0),
        };
        if unsent || matches!(status, 429 | 503) {
            return if fence.record_can_resend().is_ok() {
                retry(kind, delay)
            } else {
                retry(FailureKind::Availability, delay)
            };
        }
        if definite_refusal(status) {
            if decision.prior_send_upper_bound > 0 {
                return uncertain(kind);
            }
            return if fence.record_can_resend().is_ok() {
                reject("providerRejected", kind)
            } else {
                retry(FailureKind::Availability, 0.0)
            };
        }
        if decision.prior_send_upper_bound.saturating_add(1) < call.max_sends() {
            retry(kind, delay)
        } else {
            uncertain(kind)
        }
    }
}
impl CreateTaskOperation {
    fn task_fields(
        &self,
        response: &mut ProviderHttpResponse,
        token: &str,
    ) -> Result<ProviderFields, (FailureKind, bool)> {
        let bytes = providerhttp::read_bounded_body(response, self.0.max_response_bytes).map_err(
            |error| match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => {
                    (FailureKind::ResponseTooLarge, false)
                }
                _ => (FailureKind::Protocol, true),
            },
        )?;
        if bytes
            .windows(token.len())
            .any(|window| window == token.as_bytes())
        {
            return Err((FailureKind::Protocol, false));
        }
        serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| (FailureKind::Protocol, false))
    }
    fn read_created(
        &self,
        credentials: &Credentials,
        id: &str,
        saved: bool,
        deadline: Instant,
    ) -> MutationAttempt<Task> {
        let response = self.0.send_with_credentials(
            "GET",
            &format!("/tasks/{id}"),
            None,
            credentials,
            deadline,
        );
        let (kind, transient, delay) = match response {
            Err(kind) => (kind, true, 0.0),
            Ok(mut response) if (200..300).contains(&response.status()) => {
                match self.task_fields(&mut response, credentials.api_token.reveal()) {
                    Ok(wire) => {
                        return match decode_task(&wire).filter(|task| task.id == id) {
                            Some(task) => created(task),
                            None => uncertain(FailureKind::Protocol),
                        };
                    }
                    Err((kind, transient)) => (kind, transient, 0.0),
                }
            }
            Ok(response) => (
                http_failure_kind(response.status()),
                matches!(response.status(), 408 | 429 | 500..),
                retry_delay(&response),
            ),
        };
        if saved && transient {
            retry(kind, delay)
        } else {
            uncertain(FailureKind::Protocol)
        }
    }
}
fn created(task: Task) -> MutationAttempt<Task> {
    MutationAttempt::branch("created", task, Receipt::default(), None)
}
fn uncertain(kind: FailureKind) -> MutationAttempt<Task> {
    MutationAttempt::uncertain(
        Task::default(),
        Failure::new(
            kind,
            "todoist",
            "createTask",
            "Todoist creation could not be confirmed",
        ),
        Receipt::default(),
    )
}
fn retry(kind: FailureKind, delay: f64) -> MutationAttempt<Task> {
    MutationAttempt::retry(
        Failure::new(
            kind,
            "todoist",
            "createTask",
            "Todoist creation requires another attempt",
        ),
        delay,
    )
}
fn reject(branch: &str, kind: FailureKind) -> MutationAttempt<Task> {
    MutationAttempt::branch(
        branch,
        Task::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            "todoist",
            "createTask",
            if branch == "defect" {
                "Invalid Todoist task input or credentials"
            } else {
                "Todoist rejected the creation"
            },
        )),
    )
}

/// Bind the createTask Mutation and its typed branches to a Todoist Step.
pub fn new_create_task_step<I>(
    config: MutationStepConfig<I, CreateTaskOperation>,
) -> Result<MutationStep<I, CreateTaskOperation>, ValidationError> {
    if config.connection.provider != "todoist" {
        return Err(ValidationError::new("Todoist provider differs"));
    }
    MutationStep::new(config)
}
