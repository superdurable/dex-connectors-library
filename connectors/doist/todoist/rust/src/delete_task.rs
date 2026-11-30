// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions,
    operations::{definite_refusal, http_failure_kind, retry_delay, valid_id},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

/// Identifies the task to delete, including its subtasks.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DeleteTaskInput {
    /// Immutable Todoist task ID.
    pub task_id: String,
}
/// Identifies the task deleted or already absent.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DeleteTaskOutcome {
    /// Task ID supplied to the deletion.
    pub task_id: String,
}
/// Deletes one task. An unknown outcome can safely retry against the same task ID.
pub struct DeleteTaskOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteTaskOperation {
    type Input = DeleteTaskInput;
    type Output = DeleteTaskOutcome;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteTask::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure = |kind, message: &str| Failure::new(kind, "todoist", "deleteTask", message);
        let reject = |branch, kind, message| {
            MutationAttempt::branch(
                branch,
                DeleteTaskOutcome::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        if !valid_id(&input.task_id) {
            return reject("defect", FailureKind::Validation, "Invalid Todoist task ID");
        }
        let response = match self
            .0
            .send(call, "DELETE", &format!("/tasks/{}", input.task_id))
        {
            Ok((response, _)) => response,
            Err(FailureKind::Authentication) => {
                return reject(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Todoist credentials",
                );
            }
            Err(kind) => {
                return MutationAttempt::retry(
                    failure(kind, "Todoist deletion could not be confirmed"),
                    0.0,
                );
            }
        };
        let status = response.status();
        let value = DeleteTaskOutcome {
            task_id: input.task_id.clone(),
        };
        let kind = http_failure_kind(status);
        match status {
            200..=299 => MutationAttempt::branch("deleted", value, Receipt::default(), None),
            404 => MutationAttempt::branch(
                "alreadyAbsent",
                value,
                Receipt::default(),
                Some(failure(kind, "Todoist found no task with that ID")),
            ),
            status if definite_refusal(status) => {
                reject("providerRejected", kind, "Todoist rejected the deletion")
            }
            _ => {
                let delay = retry_delay(&response);
                MutationAttempt::retry(
                    failure(kind, "Todoist deletion could not be confirmed"),
                    delay,
                )
            }
        }
    }
}
/// Bind the deleteTask Mutation to its connection and typed Step branches.
pub fn new_delete_task_step<I>(
    config: MutationStepConfig<I, DeleteTaskOperation>,
) -> Result<MutationStep<I, DeleteTaskOperation>, ValidationError> {
    if config.connection.provider != "todoist" {
        return Err(ValidationError::new("Todoist provider differs"));
    }
    MutationStep::new(config)
}
