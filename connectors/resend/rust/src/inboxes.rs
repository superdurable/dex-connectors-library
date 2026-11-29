// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend inboxes query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects an inbox by ID or email address.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetInboxInput {
    /// The inbox ID or email address.
    pub id: String,
}
/// Contains safe inbox metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct Inbox {
    /// The inbox ID.
    pub id: String,
    /// The internal display name.
    pub name: String,
    /// The inbox address.
    pub email_address: String,
    /// The sending domain ID.
    pub domain_id: String,
    /// The optional forwarding destination.
    pub receiving_address: String,
    /// The recipient-visible sender name.
    pub from_name: String,
    /// Counts unread threads in the inbox folder.
    pub unread: i64,
    /// Counts unsent drafts.
    pub drafts: i64,
    /// The newest received email timestamp.
    pub last_received: String,
    /// The creation timestamp.
    pub created_at: String,
    /// The update timestamp.
    pub updated_at: String,
}
/// Cursor and limit for listInboxes.
pub type ListInboxesInput = crate::PageInput;
/// Contains one inbox page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxPage {
    /// Safe inbox metadata.
    pub data: Vec<Inbox>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Identifies an inbox thread.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetInboxThreadInput {
    /// The inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// The thread ID.
    #[serde(rename = "threadId")]
    pub thread_id: String,
}
/// Identifies a changed thread.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxThreadReference {
    /// The thread ID.
    pub id: String,
    /// The thread folder after a change.
    pub folder: String,
    /// Reports whether all messages are read after a change.
    pub read: bool,
}
/// Selects all labels on one inbox.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListInboxLabelsInput {
    /// The inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
}
/// Contains label metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxLabel {
    /// The label ID.
    pub id: String,
    /// The label name.
    pub name: String,
    /// The uppercase #RRGGBB color.
    pub color: String,
    /// The creation timestamp.
    pub created_at: String,
}
/// Contains all labels on one inbox.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxLabelList {
    /// The labels.
    pub data: Vec<InboxLabel>,
}
/// Selects one inbox's agent settings.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetInboxAgentInput {
    /// The inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
}
/// Exposes agent tone and actions without instructions.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxAgentSettings {
    /// Concise_professional, concise_casual, expanded_professional, or expanded_casual.
    pub tone: String,
    /// Enabled provider action names.
    pub actions: Vec<String>,
}
pub(super) fn decode_inbox(fields: &ProviderFields) -> Option<Inbox> {
    Some(Inbox {
        id: fields.value_or_default("id")?,
        name: fields.value_or_default("name")?,
        email_address: fields.value_or_default("email_address")?,
        domain_id: fields.value_or_default("domain_id")?,
        receiving_address: fields.value_or_default("receiving_address")?,
        from_name: fields.value_or_default("from_name")?,
        unread: fields.integer("unread")?,
        drafts: fields.integer("drafts")?,
        last_received: fields.value_or_default("last_received")?,
        created_at: fields.value_or_default("created_at")?,
        updated_at: fields.value_or_default("updated_at")?,
    })
}
fn decode_inbox_page(fields: &ProviderFields) -> Option<InboxPage> {
    Some(InboxPage {
        data: fields.records("data", true, decode_inbox)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
pub(super) fn decode_inbox_thread_reference(
    fields: &ProviderFields,
) -> Option<InboxThreadReference> {
    Some(InboxThreadReference {
        id: fields.value_or_default("id")?,
        folder: fields.value_or_default("folder")?,
        read: fields.value_or_default("read")?,
    })
}
fn decode_inbox_label(fields: &ProviderFields) -> Option<InboxLabel> {
    Some(InboxLabel {
        id: fields.value_or_default("id")?,
        name: fields.value_or_default("name")?,
        color: fields.value_or_default("color")?,
        created_at: fields.value_or_default("created_at")?,
    })
}
pub(super) fn decode_inbox_label_list(fields: &ProviderFields) -> Option<InboxLabelList> {
    Some(InboxLabelList {
        data: fields.records("data", true, decode_inbox_label)?,
    })
}
fn decode_inbox_agent_settings(fields: &ProviderFields) -> Option<InboxAgentSettings> {
    Some(InboxAgentSettings {
        tone: fields.value_or_default("tone")?,
        actions: fields
            .optional::<Vec<Option<String>>>("actions")
            .ok()??
            .into_iter()
            .map(Option::unwrap_or_default)
            .collect(),
    })
}
/// Bound getInbox query.
pub struct GetInboxOperation(pub(crate) Arc<Client>);
impl Query for GetInboxOperation {
    type Input = GetInboxInput;
    type Output = Inbox;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInbox::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getInbox",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/inboxes/{id}"),
            "found",
            |fields| {
                let value = decode_inbox(fields)?;
                (!value.id.is_empty() && !value.email_address.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getInbox to its Resend connection and branch targets.
pub fn new_get_inbox_step<I>(
    config: QueryStepConfig<I, GetInboxOperation>,
) -> Result<QueryStep<I, GetInboxOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listInboxes query.
pub struct ListInboxesOperation(pub(crate) Arc<Client>);
impl Query for ListInboxesOperation {
    type Input = ListInboxesInput;
    type Output = InboxPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInboxes::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listInboxes",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/inboxes{query}"),
            "listed",
            decode_inbox_page,
        )
    }
}
/// Bind listInboxes to its Resend connection and branch targets.
pub fn new_list_inboxes_step<I>(
    config: QueryStepConfig<I, ListInboxesOperation>,
) -> Result<QueryStep<I, ListInboxesOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getInboxThread query.
pub struct GetInboxThreadOperation(pub(crate) Arc<Client>);
impl Query for GetInboxThreadOperation {
    type Input = GetInboxThreadInput;
    type Output = InboxThreadReference;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInboxThread::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.inbox_id.trim().is_empty() || input.thread_id.trim().is_empty() {
            return failed(
                "getInboxThread",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let inbox_id = crate::queries::escape_component(&input.inbox_id, false);
        let thread_id = crate::queries::escape_component(&input.thread_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/inboxes/{inbox_id}/threads/{thread_id}"),
            "found",
            |fields| {
                let value = decode_inbox_thread_reference(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getInboxThread to its Resend connection and branch targets.
pub fn new_get_inbox_thread_step<I>(
    config: QueryStepConfig<I, GetInboxThreadOperation>,
) -> Result<QueryStep<I, GetInboxThreadOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listInboxLabels query.
pub struct ListInboxLabelsOperation(pub(crate) Arc<Client>);
impl Query for ListInboxLabelsOperation {
    type Input = ListInboxLabelsInput;
    type Output = InboxLabelList;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListInboxLabels::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.inbox_id.trim().is_empty() {
            return failed(
                "listInboxLabels",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let inbox_id = crate::queries::escape_component(&input.inbox_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/inboxes/{inbox_id}/labels"),
            "listed",
            decode_inbox_label_list,
        )
    }
}
/// Bind listInboxLabels to its Resend connection and branch targets.
pub fn new_list_inbox_labels_step<I>(
    config: QueryStepConfig<I, ListInboxLabelsOperation>,
) -> Result<QueryStep<I, ListInboxLabelsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getInboxAgent query.
pub struct GetInboxAgentOperation(pub(crate) Arc<Client>);
impl Query for GetInboxAgentOperation {
    type Input = GetInboxAgentInput;
    type Output = InboxAgentSettings;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInboxAgent::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.inbox_id.trim().is_empty() {
            return failed(
                "getInboxAgent",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let inbox_id = crate::queries::escape_component(&input.inbox_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/inboxes/{inbox_id}/agent"),
            "found",
            decode_inbox_agent_settings,
        )
    }
}
/// Bind getInboxAgent to its Resend connection and branch targets.
pub fn new_get_inbox_agent_step<I>(
    config: QueryStepConfig<I, GetInboxAgentOperation>,
) -> Result<QueryStep<I, GetInboxAgentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
