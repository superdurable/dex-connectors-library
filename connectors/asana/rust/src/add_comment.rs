// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::UserReference;
use crate::{
    AddCommentInput, AddCommentOutput, Client, generated_definitions,
    provider_fields::ProviderFields,
    task::{valid_gid, valid_text},
    task_write::TaskWrite,
};
use dex_connectors_sdk::{
    Call, CallId, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition, MutationStep,
    MutationStepConfig, Rfc3339NanoTimestamp, ValidationError,
};
use serde_json::json;
use std::sync::Arc;

/// Add a plain-text task comment and recover an accepted write by its provider ID.
pub struct AddCommentOperation(pub(crate) Arc<Client>);
impl Mutation for AddCommentOperation {
    type Input = AddCommentInput;
    type Output = AddCommentOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::AddComment::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let id = input.task_id.trim();
        let echo = AddCommentOutput {
            task_id: id.to_owned(),
            ..Default::default()
        };
        let request = (valid_gid(id) && !input.text.trim().is_empty() && valid_text(&input.text))
            .then(|| (format!("/tasks/{id}/stories"), json!({"text":input.text})));
        TaskWrite {
            operation: "addComment",
            success: "added",
            not_found: "notFound",
            resource_path: "/stories",
            fields: "gid,created_at,created_by.gid,created_by.name,resource_subtype",
            decode,
        }
        .invoke(&self.0, call, self.definition(), echo, request)
    }
}

/// Bind the addComment Mutation to its Asana connection and branch targets.
pub fn new_add_comment_step<I>(
    config: MutationStepConfig<I, AddCommentOperation>,
) -> Result<MutationStep<I, AddCommentOperation>, ValidationError> {
    if config.connection.provider != "asana" {
        return Err(ValidationError::new("Asana connection provider differs"));
    }
    MutationStep::new(config)
}
fn decode(
    row: &ProviderFields,
    id: &str,
    mut output: AddCommentOutput,
) -> Option<AddCommentOutput> {
    output.comment_id = id.to_owned();
    output.author = row
        .read::<ProviderFields>("created_by")?
        .reference(|id, name| UserReference { id, name })?;
    let timestamp: String = row.read("created_at")?;
    output.created_at = Rfc3339NanoTimestamp::from_wire(&timestamp)
        .ok()
        .map(|t| t.to_utc());
    Some(output)
}
