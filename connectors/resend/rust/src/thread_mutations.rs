// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, InboxLabel, InboxThreadReference, generated_definitions,
    resource_query_parameters::segment,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json};
use std::sync::Arc;

fn thread_path(inbox: &str, thread: &str) -> Option<String> {
    Some(format!(
        "/inboxes/{}/threads/{}",
        segment(inbox)?,
        segment(thread)?
    ))
}
/// Wire fields for UpdateInboxThreadInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateInboxThreadInput {
    /// Inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// Resend thread ID.
    #[serde(rename = "threadId")]
    pub thread_id: String,
    /// Optional flag marking the thread read or unread.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub read: Option<bool>,
    /// Optional destination inbox, archive, spam or trash.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub folder: Option<String>,
}
/// Wire fields for ChangeInboxThreadLabelsInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ChangeInboxThreadLabelsInput {
    /// Inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// Resend thread ID.
    #[serde(rename = "threadId")]
    pub thread_id: String,
    /// Ordered label IDs. For replacement, null and an empty list retain their wire meanings.
    pub labels: Option<Vec<String>>,
}
/// Wire fields for RemoveInboxThreadLabelInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct RemoveInboxThreadLabelInput {
    /// Inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// Resend thread ID.
    #[serde(rename = "threadId")]
    pub thread_id: String,
    /// Resend label ID to remove.
    #[serde(rename = "labelId")]
    pub label_id: String,
}
/// Wire fields for InboxThreadLabelList.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxThreadLabelList {
    /// Label records in provider order.
    pub data: Vec<InboxLabel>,
}

impl UpdateInboxThreadInput {
    fn fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(read) = self.read {
            fields.insert("read".into(), json!(read));
        }
        if let Some(folder) = &self.folder {
            if !matches!(folder.as_str(), "archive" | "inbox" | "trash" | "spam") {
                return None;
            }
            fields.insert("folder".into(), json!(folder));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}
impl ChangeInboxThreadLabelsInput {
    fn fields(&self, minimum: usize, maximum: usize) -> Option<Value> {
        let selected = self.labels.as_deref().unwrap_or_default();
        ((minimum..=maximum).contains(&selected.len())
            && selected.iter().all(|id| !id.trim().is_empty()))
        .then(|| json!({"labels":self.labels}))
    }
}
fn updated_thread(fields: &crate::provider_fields::ProviderFields) -> Option<InboxThreadReference> {
    let thread = crate::inboxes::decode_inbox_thread_reference(fields)?;
    (!thread.id.is_empty()).then_some(thread)
}
fn thread_labels(fields: &crate::provider_fields::ProviderFields) -> Option<InboxThreadLabelList> {
    Some(InboxThreadLabelList {
        data: crate::inboxes::decode_inbox_label_list(fields)?.data,
    })
}

/// The updateInboxThread mutation bound to a Resend client.
pub struct UpdateInboxThreadOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateInboxThreadOperation {
    type Input = UpdateInboxThreadInput;
    type Output = InboxThreadReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateInboxThread::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(thread), Some(body)) = (
            thread_path(&input.inbox_id, &input.thread_id),
            input.fields(),
        ) else {
            return crate::mutation_failure(
                "updateInboxThread",
                "defect",
                FailureKind::Validation,
                "invalid thread selection or settings",
            );
        };
        self.0.update_resource(
            call,
            "updateInboxThread",
            &thread,
            "PATCH",
            body,
            updated_thread,
        )
    }
}
/// Bind updateInboxThread to a named Resend connection and its branch targets.
pub fn new_update_inbox_thread_step<I>(
    config: MutationStepConfig<I, UpdateInboxThreadOperation>,
) -> Result<MutationStep<I, UpdateInboxThreadOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// The addInboxThreadLabels mutation bound to a Resend client.
pub struct AddInboxThreadLabelsOperation(pub(crate) Arc<Client>);
impl Mutation for AddInboxThreadLabelsOperation {
    type Input = ChangeInboxThreadLabelsInput;
    type Output = InboxThreadLabelList;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::AddInboxThreadLabels::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(thread), Some(body)) = (
            thread_path(&input.inbox_id, &input.thread_id),
            input.fields(1, 10),
        ) else {
            return crate::mutation_failure(
                "addInboxThreadLabels",
                "defect",
                FailureKind::Validation,
                "invalid thread selection or settings",
            );
        };
        self.0.update_resource(
            call,
            "addInboxThreadLabels",
            &format!("{thread}/labels"),
            "POST",
            body,
            thread_labels,
        )
    }
}
/// Bind addInboxThreadLabels to a named Resend connection and its branch targets.
pub fn new_add_inbox_thread_labels_step<I>(
    config: MutationStepConfig<I, AddInboxThreadLabelsOperation>,
) -> Result<MutationStep<I, AddInboxThreadLabelsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// The setInboxThreadLabels mutation bound to a Resend client.
pub struct SetInboxThreadLabelsOperation(pub(crate) Arc<Client>);
impl Mutation for SetInboxThreadLabelsOperation {
    type Input = ChangeInboxThreadLabelsInput;
    type Output = InboxThreadLabelList;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SetInboxThreadLabels::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(thread), Some(body)) = (
            thread_path(&input.inbox_id, &input.thread_id),
            input.fields(0, 100),
        ) else {
            return crate::mutation_failure(
                "setInboxThreadLabels",
                "defect",
                FailureKind::Validation,
                "invalid thread selection or settings",
            );
        };
        self.0.update_resource(
            call,
            "setInboxThreadLabels",
            &format!("{thread}/labels"),
            "PUT",
            body,
            thread_labels,
        )
    }
}
/// Bind setInboxThreadLabels to a named Resend connection and its branch targets.
pub fn new_set_inbox_thread_labels_step<I>(
    config: MutationStepConfig<I, SetInboxThreadLabelsOperation>,
) -> Result<MutationStep<I, SetInboxThreadLabelsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// The removeInboxThreadLabel mutation bound to a Resend client.
pub struct RemoveInboxThreadLabelOperation(pub(crate) Arc<Client>);
impl Mutation for RemoveInboxThreadLabelOperation {
    type Input = RemoveInboxThreadLabelInput;
    type Output = InboxThreadLabelList;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::RemoveInboxThreadLabel::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(thread), Some(label)) = (
            thread_path(&input.inbox_id, &input.thread_id),
            segment(&input.label_id),
        ) else {
            return crate::mutation_failure(
                "removeInboxThreadLabel",
                "defect",
                FailureKind::Validation,
                "invalid thread selection or settings",
            );
        };
        self.0.mutate_resource(
            call,
            "removeInboxThreadLabel",
            &format!("{thread}/labels/{label}"),
            "DELETE",
            "updated",
            thread_labels,
        )
    }
}
/// Bind removeInboxThreadLabel to a named Resend connection and its branch targets.
pub fn new_remove_inbox_thread_label_step<I>(
    config: MutationStepConfig<I, RemoveInboxThreadLabelOperation>,
) -> Result<MutationStep<I, RemoveInboxThreadLabelOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
