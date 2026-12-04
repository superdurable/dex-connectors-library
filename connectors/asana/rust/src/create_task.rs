// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, CreateTaskInput, CreateTaskOutput, generated_definitions,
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

/// Create a task in one project or workspace and recover an accepted write by its provider ID.
pub struct CreateTaskOperation(pub(crate) Arc<Client>);
impl Mutation for CreateTaskOperation {
    type Input = CreateTaskInput;
    type Output = CreateTaskOutput;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateTask::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let echo = CreateTaskOutput {
            name: input.name.trim().to_owned(),
            project_id: input.project_id.trim().to_owned(),
            workspace_id: input.workspace_id.trim().to_owned(),
            section_id: input.section_id.trim().to_owned(),
            ..Default::default()
        };
        let request = create_fields(input, &echo).map(|fields| ("/tasks".into(), fields));
        TaskWrite {
            operation: "createTask",
            success: "created",
            not_found: "providerRejected",
            resource_path: "/tasks",
            fields: "gid,name,permalink_url,created_at",
            decode,
        }
        .invoke(&self.0, call, self.definition(), echo, request)
    }
}

/// Bind the createTask Mutation to its Asana connection and branch targets.
pub fn new_create_task_step<I>(
    config: MutationStepConfig<I, CreateTaskOperation>,
) -> Result<MutationStep<I, CreateTaskOperation>, ValidationError> {
    if config.connection.provider != "asana" {
        return Err(ValidationError::new("Asana connection provider differs"));
    }
    MutationStep::new(config)
}
fn decode(
    row: &ProviderFields,
    id: &str,
    mut output: CreateTaskOutput,
) -> Option<CreateTaskOutput> {
    output.task_id = id.to_owned();
    output.permalink_url = row.read("permalink_url")?;
    let timestamp: String = row.read("created_at")?;
    output.created_at = Rfc3339NanoTimestamp::from_wire(&timestamp)
        .ok()
        .map(|t| t.to_utc());
    Some(output)
}

fn create_fields(input: &CreateTaskInput, echo: &CreateTaskOutput) -> Option<serde_json::Value> {
    let project = &echo.project_id;
    let workspace = &echo.workspace_id;
    let section = &echo.section_id;
    if echo.name.is_empty()
        || echo.name.chars().count() > 1024
        || echo.name.chars().any(|c| c < ' ' || c == '\x7f')
        || !valid_text(&input.notes)
        || project.is_empty() == workspace.is_empty()
    {
        return None;
    }
    let mut fields = json!({"name":echo.name});
    if !input.notes.trim().is_empty() {
        fields["notes"] = json!(input.notes);
    }
    if project.is_empty() {
        if !section.is_empty() || !valid_gid(workspace) {
            return None;
        }
        fields["workspace"] = json!(workspace);
    } else {
        if !valid_gid(project) {
            return None;
        }
        if section.is_empty() {
            fields["projects"] = json!([project]);
        } else {
            if !valid_gid(section) {
                return None;
            }
            fields["memberships"] = json!([{"project":project,"section":section}]);
        }
    }
    let assignee = input.assignee_id.trim();
    if !assignee.is_empty() {
        if !crate::task::valid_assignee(assignee) {
            return None;
        }
        fields["assignee"] = json!(assignee);
    }
    let due = input.due_on.trim();
    if !due.is_empty() {
        Rfc3339NanoTimestamp::from_wire(&format!("{due}T00:00:00Z")).ok()?;
        fields["due_on"] = json!(due);
    }
    if !input.custom_fields.is_empty() {
        fields["custom_fields"] =
            serde_json::Value::Object(crate::task::custom_fields(&input.custom_fields)?);
    }
    Some(fields)
}
