// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::BroadcastReference;
use crate::EmailReference;
use crate::{Client, DomainReference, generated_definitions, resource_query_parameters::segment};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json};
use std::sync::Arc;
/// Wire fields for UpdateContactInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateContactInput {
    /// IDOrEmail is the contact ID or email address.
    #[serde(rename = "idOrEmail")]
    pub id_or_email: String,
    /// FirstName is the contact's given name; blank clears it.
    #[serde(rename = "firstName")]
    pub first_name: String,
    /// LastName is the contact's family name; blank clears it.
    #[serde(rename = "lastName")]
    pub last_name: String,
    /// Unsubscribed is the desired global subscription state.
    pub unsubscribed: bool,
}
/// Wire fields for ContactReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactReference {
    /// ID is the changed contact's stable identifier.
    pub id: String,
}

impl UpdateContactInput {
    fn path(&self) -> Option<String> {
        Some(format!("/contacts/{}", segment(&self.id_or_email)?))
    }
}
/// The updateContact mutation bound to a Resend client.
pub struct UpdateContactOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateContactOperation {
    type Input = UpdateContactInput;
    type Output = ContactReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateContact::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.path() else {
            return crate::mutation_failure(
                "updateContact",
                "defect",
                FailureKind::Validation,
                "invalid Resend contact identifier",
            );
        };
        self.0.update_resource(
            call,
            "updateContact",
            &path,
            "PATCH",
            input.update_fields(),
            |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| ContactReference { id })
            },
        )
    }
}
/// Bind updateContact to a named Resend connection and its branch targets.
pub fn new_update_contact_step<I>(
    config: MutationStepConfig<I, UpdateContactOperation>,
) -> Result<MutationStep<I, UpdateContactOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Wire fields for UpdateDomainInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateDomainInput {
    /// ID is the domain ID from Resend's Domains page.
    pub id: String,
    /// OpenTracking sets whether email opens are tracked.
    #[serde(rename = "openTracking")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub open_tracking: Option<bool>,
    /// ClickTracking sets whether link clicks are tracked.
    #[serde(rename = "clickTracking")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub click_tracking: Option<bool>,
    /// TrackingSubdomain is the desired DNS label for tracking links.
    #[serde(rename = "trackingSubdomain")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub tracking_subdomain: Option<String>,
    /// TLS is opportunistic or enforced.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub tls: Option<String>,
    /// Sending is enabled or disabled; nil preserves the current capability.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub sending: Option<String>,
    /// Receiving is enabled or disabled; nil preserves the current capability.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub receiving: Option<String>,
}

impl UpdateDomainInput {
    fn path(&self) -> Option<String> {
        Some(format!("/domains/{}", segment(&self.id)?))
    }
}
/// The updateDomain mutation bound to a Resend client.
pub struct UpdateDomainOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateDomainOperation {
    type Input = UpdateDomainInput;
    type Output = DomainReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateDomain::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateDomain",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateDomain", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| DomainReference { id })
            })
    }
}
/// Bind updateDomain to a named Resend connection and its branch targets.
pub fn new_update_domain_step<I>(
    config: MutationStepConfig<I, UpdateDomainOperation>,
) -> Result<MutationStep<I, UpdateDomainOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Wire fields for UpdateSegmentInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateSegmentInput {
    /// ID is the segment ID.
    pub id: String,
    /// Name is the replacement segment name.
    pub name: String,
}
/// Wire fields for SegmentReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct SegmentReference {
    /// ID is the stable provider segment ID.
    pub id: String,
}

impl UpdateSegmentInput {
    fn path(&self) -> Option<String> {
        Some(format!("/segments/{}", segment(&self.id)?))
    }
}
/// The updateSegment mutation bound to a Resend client.
pub struct UpdateSegmentOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateSegmentOperation {
    type Input = UpdateSegmentInput;
    type Output = SegmentReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateSegment::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateSegment",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateSegment", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| SegmentReference { id })
            })
    }
}
/// Bind updateSegment to a named Resend connection and its branch targets.
pub fn new_update_segment_step<I>(
    config: MutationStepConfig<I, UpdateSegmentOperation>,
) -> Result<MutationStep<I, UpdateSegmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Wire fields for UpdateTopicInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateTopicInput {
    /// ID is the topic ID.
    pub id: String,
    /// Name changes the topic name when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// Description changes the description when non-nil; blank clears it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub description: Option<String>,
    /// Visibility changes public or private visibility when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub visibility: Option<String>,
}
/// Wire fields for TopicReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct TopicReference {
    /// ID is the stable provider topic ID.
    pub id: String,
}

impl UpdateTopicInput {
    fn path(&self) -> Option<String> {
        Some(format!("/topics/{}", segment(&self.id)?))
    }
}
/// The updateTopic mutation bound to a Resend client.
pub struct UpdateTopicOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateTopicOperation {
    type Input = UpdateTopicInput;
    type Output = TopicReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateTopic::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateTopic",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateTopic", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| TopicReference { id })
            })
    }
}
/// Bind updateTopic to a named Resend connection and its branch targets.
pub fn new_update_topic_step<I>(
    config: MutationStepConfig<I, UpdateTopicOperation>,
) -> Result<MutationStep<I, UpdateTopicOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Wire fields for UpdateInboxLabelInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateInboxLabelInput {
    /// InboxID is the inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// LabelID is the label ID.
    #[serde(rename = "labelId")]
    pub label_id: String,
    /// Name replaces the label name when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// Color replaces the #RRGGBB color when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub color: Option<String>,
}
/// Wire fields for InboxLabelReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxLabelReference {
    /// ID is the provider label ID.
    pub id: String,
}

impl UpdateInboxLabelInput {
    fn path(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/labels/{}",
            segment(&self.inbox_id)?,
            segment(&self.label_id)?
        ))
    }
}
/// The updateInboxLabel mutation bound to a Resend client.
pub struct UpdateInboxLabelOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateInboxLabelOperation {
    type Input = UpdateInboxLabelInput;
    type Output = InboxLabelReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateInboxLabel::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateInboxLabel",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateInboxLabel", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields)
                    .map(|id| InboxLabelReference { id })
            })
    }
}
/// Bind updateInboxLabel to a named Resend connection and its branch targets.
pub fn new_update_inbox_label_step<I>(
    config: MutationStepConfig<I, UpdateInboxLabelOperation>,
) -> Result<MutationStep<I, UpdateInboxLabelOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl UpdateContactInput {
    fn update_fields(&self) -> Value {
        json!({"first_name":self.first_name,"last_name":self.last_name,"unsubscribed":self.unsubscribed})
    }
}
impl UpdateSegmentInput {
    fn update_fields(&self) -> Option<Value> {
        (!self.name.trim().is_empty()).then(|| json!({"name":self.name}))
    }
}
impl UpdateTopicInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(name) = &self.name {
            if name.trim().is_empty() || name.len() > 50 {
                return None;
            }
            fields.insert("name".into(), json!(name));
        }
        if let Some(description) = &self.description {
            if description.len() > 200 {
                return None;
            }
            fields.insert("description".into(), json!(description));
        }
        if let Some(visibility) = &self.visibility {
            if !matches!(visibility.as_str(), "" | "public" | "private") {
                return None;
            }
            fields.insert("visibility".into(), json!(visibility));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}
impl UpdateInboxLabelInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(name) = &self.name {
            if name.trim().is_empty() {
                return None;
            }
            fields.insert("name".into(), json!(name));
        }
        if let Some(color) = &self.color {
            if color.len() != 7
                || !color.starts_with('#')
                || !color.as_bytes()[1..].iter().all(u8::is_ascii_hexdigit)
            {
                return None;
            }
            fields.insert("color".into(), json!(color));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}
impl UpdateDomainInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(open) = self.open_tracking {
            fields.insert("open_tracking".into(), json!(open));
        }
        if let Some(click) = self.click_tracking {
            fields.insert("click_tracking".into(), json!(click));
        }
        if let Some(label) = &self.tracking_subdomain {
            if label.trim().is_empty() {
                return None;
            }
            fields.insert("tracking_subdomain".into(), json!(label));
        }
        if let Some(tls) = &self.tls {
            if !matches!(tls.as_str(), "enforced" | "opportunistic") {
                return None;
            }
            fields.insert("tls".into(), json!(tls));
        }
        let mut capabilities = Map::new();
        for (key, setting) in [
            ("sending", self.sending.as_deref()),
            ("receiving", self.receiving.as_deref()),
        ] {
            if let Some(value) = setting {
                if !matches!(value, "enabled" | "disabled") {
                    return None;
                }
                capabilities.insert(key.into(), json!(value));
            }
        }
        if self.sending.as_deref() == Some("disabled")
            && self.receiving.as_deref() == Some("disabled")
        {
            return None;
        }
        if !capabilities.is_empty() {
            fields.insert("capabilities".into(), Value::Object(capabilities));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}
/// Wire fields for UpdateInboxInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateInboxInput {
    /// ID is the inbox ID or email address.
    pub id: String,
    /// Name replaces the internal name when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// FromName replaces the recipient-visible name; blank clears it.
    #[serde(rename = "fromName")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub from_name: Option<String>,
}
/// Wire fields for InboxReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxReference {
    /// ID is the provider inbox ID.
    pub id: String,
}

impl UpdateInboxInput {
    fn path(&self) -> Option<String> {
        Some(format!("/inboxes/{}", segment(&self.id)?))
    }
}
/// The updateInbox mutation bound to a Resend client.
pub struct UpdateInboxOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateInboxOperation {
    type Input = UpdateInboxInput;
    type Output = InboxReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateInbox::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateInbox",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateInbox", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| InboxReference { id })
            })
    }
}
/// Bind updateInbox to a named Resend connection and its branch targets.
pub fn new_update_inbox_step<I>(
    config: MutationStepConfig<I, UpdateInboxOperation>,
) -> Result<MutationStep<I, UpdateInboxOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl UpdateInboxInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(name) = &self.name {
            if name.trim().is_empty() {
                return None;
            }
            fields.insert("name".into(), json!(name));
        }
        if let Some(from_name) = &self.from_name {
            fields.insert("from_name".into(), json!(from_name));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}
/// Wire fields for UpdateInboxAgentInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateInboxAgentInput {
    /// InboxID is the inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// Instructions replaces the agent instructions when non-nil; do not include secrets.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub instructions: Option<String>,
    /// ClearInstructions removes existing instructions.
    #[serde(rename = "clearInstructions")]
    pub clear_instructions: bool,
    /// Tone replaces the agent's writing tone when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub tone: Option<String>,
    /// ClearTone removes an existing tone.
    #[serde(rename = "clearTone")]
    pub clear_tone: bool,
    /// Actions replaces the enabled action set when non-nil; empty disables all.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub actions: Option<Vec<String>>,
}
/// Wire fields for InboxAgentReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxAgentReference {
    /// ID is the provider agent ID.
    pub id: String,
}

impl UpdateInboxAgentInput {
    fn path(&self) -> Option<String> {
        Some(format!("/inboxes/{}/agent", segment(&self.inbox_id)?))
    }
}
/// The updateInboxAgent mutation bound to a Resend client.
pub struct UpdateInboxAgentOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateInboxAgentOperation {
    type Input = UpdateInboxAgentInput;
    type Output = InboxAgentReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateInboxAgent::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateInboxAgent",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateInboxAgent", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields)
                    .map(|id| InboxAgentReference { id })
            })
    }
}
/// Bind updateInboxAgent to a named Resend connection and its branch targets.
pub fn new_update_inbox_agent_step<I>(
    config: MutationStepConfig<I, UpdateInboxAgentOperation>,
) -> Result<MutationStep<I, UpdateInboxAgentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl UpdateInboxAgentInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if self.clear_instructions && self.instructions.is_some()
            || self.clear_tone && self.tone.is_some()
        {
            return None;
        }
        if self.clear_instructions {
            fields.insert("instructions".into(), Value::Null);
        } else if let Some(instructions) = &self.instructions {
            if instructions.trim().is_empty() {
                return None;
            }
            fields.insert("instructions".into(), json!(instructions));
        }
        if self.clear_tone {
            fields.insert("tone".into(), Value::Null);
        } else if let Some(tone) = &self.tone {
            if !matches!(
                tone.as_str(),
                "concise_professional"
                    | "concise_casual"
                    | "expanded_professional"
                    | "expanded_casual"
            ) {
                return None;
            }
            fields.insert("tone".into(), json!(tone));
        }
        if let Some(actions) = &self.actions {
            if actions.iter().any(|action| {
                !matches!(
                    action.as_str(),
                    "draft_reply"
                        | "forward_thread"
                        | "add_labels"
                        | "assign_thread"
                        | "mark_as_spam"
                        | "archive"
                        | "move_to_trash"
                )
            }) {
                return None;
            }
            fields.insert("actions".into(), json!(actions));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}
/// Wire fields for UpdateBroadcastInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateBroadcastInput {
    /// ID is the draft broadcast ID.
    pub id: String,
    /// Name replaces the draft name when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub name: Option<String>,
    /// SegmentID replaces the target segment when non-nil.
    #[serde(rename = "segmentId")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub segment_id: Option<String>,
    /// From replaces the verified sender when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub from: Option<String>,
    /// Subject replaces the subject when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub subject: Option<String>,
    /// ReplyTo replaces reply addresses when non-nil; an empty slice clears them.
    #[serde(rename = "replyTo")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub reply_to: Option<Vec<String>>,
    /// PreviewText replaces preview text when non-nil; blank clears it.
    #[serde(rename = "previewText")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub preview_text: Option<String>,
    /// HTML replaces the HTML body when non-nil; blank clears it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub html: Option<String>,
    /// Text replaces the plain-text body when non-nil; blank clears it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub text: Option<String>,
    /// TopicID replaces the topic scope when non-nil; blank clears it.
    #[serde(rename = "topicId")]
    #[serde(skip_serializing_if = "Option::is_none")]
    pub topic_id: Option<String>,
}

impl UpdateBroadcastInput {
    fn path(&self) -> Option<String> {
        Some(format!("/broadcasts/{}", segment(&self.id)?))
    }
}
/// The updateBroadcast mutation bound to a Resend client.
pub struct UpdateBroadcastOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateBroadcastOperation {
    type Input = UpdateBroadcastInput;
    type Output = BroadcastReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateBroadcast::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateBroadcast",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateBroadcast", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| BroadcastReference { id })
            })
    }
}
/// Bind updateBroadcast to a named Resend connection and its branch targets.
pub fn new_update_broadcast_step<I>(
    config: MutationStepConfig<I, UpdateBroadcastOperation>,
) -> Result<MutationStep<I, UpdateBroadcastOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Wire fields for UpdateWebhookInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateWebhookInput {
    /// ID is the webhook ID.
    pub id: String,
    /// Endpoint replaces the receiver URL when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub endpoint: Option<String>,
    /// Events replaces subscriptions when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub events: Option<Vec<String>>,
    /// Status is enabled or disabled when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub status: Option<String>,
}
/// Wire fields for WebhookReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct WebhookReference {
    /// ID is the provider webhook ID.
    pub id: String,
}

impl UpdateWebhookInput {
    fn path(&self) -> Option<String> {
        Some(format!("/webhooks/{}", segment(&self.id)?))
    }
}
/// The updateWebhook mutation bound to a Resend client.
pub struct UpdateWebhookOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateWebhookOperation {
    type Input = UpdateWebhookInput;
    type Output = WebhookReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateWebhook::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateWebhook",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateWebhook", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| WebhookReference { id })
            })
    }
}
/// Bind updateWebhook to a named Resend connection and its branch targets.
pub fn new_update_webhook_step<I>(
    config: MutationStepConfig<I, UpdateWebhookOperation>,
) -> Result<MutationStep<I, UpdateWebhookOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Wire fields for UpdateInboxDraftInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateInboxDraftInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// DraftID is the draft ID.
    #[serde(rename = "draftId")]
    pub draft_id: String,
    /// To replaces recipients when non-nil; empty clears them.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub to: Option<Vec<String>>,
    /// Cc replaces CC recipients when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub cc: Option<Vec<String>>,
    /// Bcc replaces BCC recipients when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub bcc: Option<Vec<String>>,
    /// Subject replaces the subject when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub subject: Option<String>,
    /// Text replaces the plain-text body when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub text: Option<String>,
    /// Html replaces the HTML body when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub html: Option<String>,
}
/// Wire fields for InboxDraftReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct InboxDraftReference {
    /// ID is the provider draft ID.
    pub id: String,
}

impl UpdateInboxDraftInput {
    fn path(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/drafts/{}",
            segment(&self.inbox_id)?,
            segment(&self.draft_id)?
        ))
    }
}
/// The updateInboxDraft mutation bound to a Resend client.
pub struct UpdateInboxDraftOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateInboxDraftOperation {
    type Input = UpdateInboxDraftInput;
    type Output = InboxDraftReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateInboxDraft::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateInboxDraft",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateInboxDraft", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields)
                    .map(|id| InboxDraftReference { id })
            })
    }
}
/// Bind updateInboxDraft to a named Resend connection and its branch targets.
pub fn new_update_inbox_draft_step<I>(
    config: MutationStepConfig<I, UpdateInboxDraftOperation>,
) -> Result<MutationStep<I, UpdateInboxDraftOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl UpdateBroadcastInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(value) = &self.name {
            if value.trim().is_empty() {
                return None;
            }
            fields.insert("name".into(), json!(value));
        }
        if let Some(value) = &self.segment_id {
            if value.trim().is_empty() {
                return None;
            }
            fields.insert("segment_id".into(), json!(value));
        }
        if let Some(value) = &self.from {
            if value.trim().is_empty() {
                return None;
            }
            fields.insert("from".into(), json!(value));
        }
        if let Some(value) = &self.subject {
            if value.trim().is_empty() {
                return None;
            }
            fields.insert("subject".into(), json!(value));
        }
        if let Some(value) = &self.reply_to {
            fields.insert("reply_to".into(), json!(value));
        }
        if let Some(value) = &self.preview_text {
            fields.insert("preview_text".into(), json!(value));
        }
        if let Some(value) = &self.html {
            fields.insert("html".into(), json!(value));
        }
        if let Some(value) = &self.text {
            fields.insert("text".into(), json!(value));
        }
        if let Some(value) = &self.topic_id {
            fields.insert("topic_id".into(), json!(value));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}

impl UpdateWebhookInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(value) = &self.endpoint {
            if !value.starts_with("https://") {
                return None;
            }
            fields.insert("endpoint".into(), json!(value));
        }
        if let Some(value) = &self.events {
            if value.is_empty() {
                return None;
            }
            fields.insert("events".into(), json!(value));
        }
        if let Some(value) = &self.status {
            if !matches!(value.as_str(), "enabled" | "disabled") {
                return None;
            }
            fields.insert("status".into(), json!(value));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}

impl UpdateInboxDraftInput {
    fn update_fields(&self) -> Option<Value> {
        let mut fields = Map::new();
        if let Some(value) = &self.to {
            if value.iter().any(|address| address.trim().is_empty()) {
                return None;
            }
            fields.insert("to".into(), json!(value));
        }
        if let Some(value) = &self.cc {
            if value.iter().any(|address| address.trim().is_empty()) {
                return None;
            }
            fields.insert("cc".into(), json!(value));
        }
        if let Some(value) = &self.bcc {
            if value.iter().any(|address| address.trim().is_empty()) {
                return None;
            }
            fields.insert("bcc".into(), json!(value));
        }
        if let Some(value) = &self.subject {
            fields.insert("subject".into(), json!(value));
        }
        if let Some(value) = &self.text {
            fields.insert("text".into(), json!(value));
        }
        if let Some(value) = &self.html {
            fields.insert("html".into(), json!(value));
        }
        (!fields.is_empty()).then_some(Value::Object(fields))
    }
}
/// Wire fields for UpdateEventInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateEventInput {
    /// Identifier is the event ID or name.
    pub identifier: String,
    /// Schema replaces the flat field map when non-nil.
    pub schema: Option<std::collections::BTreeMap<String, String>>,
    /// ClearSchema removes the provider schema instead of replacing it.
    #[serde(rename = "clearSchema", skip_serializing_if = "std::ops::Not::not")]
    pub clear_schema: bool,
}
/// Wire fields for EventReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EventReference {
    /// ID is the provider event ID.
    pub id: String,
}

impl UpdateEventInput {
    fn path(&self) -> Option<String> {
        Some(format!("/events/{}", segment(&self.identifier)?))
    }
}
/// The updateEvent mutation bound to a Resend client.
pub struct UpdateEventOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateEventOperation {
    type Input = UpdateEventInput;
    type Output = EventReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateEvent::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateEvent",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0
            .update_resource(call, "updateEvent", &path, "PATCH", body, |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| EventReference { id })
            })
    }
}
/// Bind updateEvent to a named Resend connection and its branch targets.
pub fn new_update_event_step<I>(
    config: MutationStepConfig<I, UpdateEventOperation>,
) -> Result<MutationStep<I, UpdateEventOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl UpdateEventInput {
    fn update_fields(&self) -> Option<Value> {
        match (&self.schema, self.clear_schema) {
            (None, true) => Some(json!({"schema":null})),
            (Some(schema), false)
                if schema.iter().all(|(key, kind)| {
                    !key.trim().is_empty()
                        && matches!(kind.as_str(), "string" | "number" | "boolean" | "date")
                }) =>
            {
                Some(json!({"schema":schema}))
            }
            _ => None,
        }
    }
}
/// Wire fields for UpdateScheduledEmailInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateScheduledEmailInput {
    /// ID is the scheduled email ID.
    pub id: String,
    /// ScheduledAt is an RFC 3339 timestamp in the future.
    #[serde(rename = "scheduledAt")]
    pub scheduled_at: String,
}

impl UpdateScheduledEmailInput {
    fn path(&self) -> Option<String> {
        Some(format!("/emails/{}", segment(&self.id)?))
    }
}
/// The updateScheduledEmail mutation bound to a Resend client.
pub struct UpdateScheduledEmailOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateScheduledEmailOperation {
    type Input = UpdateScheduledEmailInput;
    type Output = EmailReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateScheduledEmail::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateScheduledEmail",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0.update_resource(
            call,
            "updateScheduledEmail",
            &path,
            "PATCH",
            body,
            |fields| {
                crate::resource_actions::acknowledged_id(fields).map(|id| EmailReference { id })
            },
        )
    }
}
/// Bind updateScheduledEmail to a named Resend connection and its branch targets.
pub fn new_update_scheduled_email_step<I>(
    config: MutationStepConfig<I, UpdateScheduledEmailOperation>,
) -> Result<MutationStep<I, UpdateScheduledEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Wire fields for UpdateContactPropertyInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct UpdateContactPropertyInput {
    /// ID is the property ID.
    pub id: String,
    /// FallbackValue is a string or number matching the property's type.
    #[serde(rename = "fallbackValue")]
    pub fallback_value: Value,
}
/// Wire fields for ContactPropertyReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactPropertyReference {
    /// ID is the stable provider property ID.
    pub id: String,
}

impl UpdateContactPropertyInput {
    fn path(&self) -> Option<String> {
        Some(format!("/contact-properties/{}", segment(&self.id)?))
    }
}
/// The updateContactProperty mutation bound to a Resend client.
pub struct UpdateContactPropertyOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateContactPropertyOperation {
    type Input = UpdateContactPropertyInput;
    type Output = ContactPropertyReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateContactProperty::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateContactProperty",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0.update_resource(
            call,
            "updateContactProperty",
            &path,
            "PATCH",
            body,
            |fields| {
                crate::resource_actions::acknowledged_id(fields)
                    .map(|id| ContactPropertyReference { id })
            },
        )
    }
}
/// Bind updateContactProperty to a named Resend connection and its branch targets.
pub fn new_update_contact_property_step<I>(
    config: MutationStepConfig<I, UpdateContactPropertyOperation>,
) -> Result<MutationStep<I, UpdateContactPropertyOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl UpdateScheduledEmailInput {
    fn update_fields(&self) -> Option<Value> {
        static TIMESTAMP: std::sync::LazyLock<regex::Regex> = std::sync::LazyLock::new(|| {
            regex::Regex::new(r"^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))$").expect("constant timestamp pattern")
        });
        let parts = TIMESTAMP.captures(&self.scheduled_at)?;
        let number = |i| {
            parts
                .get(i)
                .map_or(Some(0u32), |part| part.as_str().parse().ok())
        };
        let year = number(1)?;
        let days = match number(2)? {
            1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
            4 | 6 | 9 | 11 => 30,
            2 if year.is_multiple_of(400)
                || (year.is_multiple_of(4) && !year.is_multiple_of(100)) =>
            {
                29
            }
            2 => 28,
            _ => return None,
        };
        if !(1..=days).contains(&number(3)?)
            || number(4)? >= 24
            || number(5)? >= 60
            || number(6)? >= 60
            || number(7)? > 24
            || number(8)? > 60
        {
            return None;
        }
        Some(json!({"scheduled_at":self.scheduled_at}))
    }
}
impl UpdateContactPropertyInput {
    fn update_fields(&self) -> Option<Value> {
        if !(self.fallback_value.is_string() || self.fallback_value.is_number()) {
            return None;
        }
        Some(
            json!({"fallback_value":crate::contact_property_queries::untyped_json(self.fallback_value.clone())?}),
        )
    }
}
/// One topic ID and its subscription preference.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ContactTopicSubscription {
    /// The topic ID.
    pub id: String,
    /// The subscription preference.
    pub subscription: String,
}
/// Replaces topic subscriptions for a contact.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdateContactTopicsInput {
    /// The contact ID or email address.
    #[serde(rename = "contactId")]
    pub contact_id: String,
    /// The desired topic subscriptions, in order.
    pub topics: Option<Vec<ContactTopicSubscription>>,
}
/// The contact ID and topic subscriptions confirmed by Resend.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct UpdatedContactTopics {
    /// The provider contact ID.
    pub contact_id: String,
    /// The topic subscriptions returned by Resend.
    pub topics: Vec<ContactTopicSubscription>,
}

impl UpdateContactTopicsInput {
    fn path(&self) -> Option<String> {
        Some(format!("/contacts/{}/topics", segment(&self.contact_id)?))
    }
}
/// The updateContactTopics mutation bound to a Resend client.
pub struct UpdateContactTopicsOperation(pub(crate) Arc<Client>);
impl Mutation for UpdateContactTopicsOperation {
    type Input = UpdateContactTopicsInput;
    type Output = UpdatedContactTopics;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::UpdateContactTopics::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let (Some(path), Some(body)) = (input.path(), input.update_fields()) else {
            return crate::mutation_failure(
                "updateContactTopics",
                "defect",
                FailureKind::Validation,
                "invalid Resend update fields or identifier",
            );
        };
        self.0.update_resource(
            call,
            "updateContactTopics",
            &path,
            "PATCH",
            body,
            |fields| {
                let contact_id: String = fields.value_or_default("contact_id")?;
                if contact_id.is_empty() {
                    return None;
                }
                Some(UpdatedContactTopics {
                    contact_id,
                    topics: fields.records("topics", true, |topic| {
                        Some(ContactTopicSubscription {
                            id: topic.value_or_default("id")?,
                            subscription: topic.value_or_default("subscription")?,
                        })
                    })?,
                })
            },
        )
    }
}
/// Bind updateContactTopics to a named Resend connection and its branch targets.
pub fn new_update_contact_topics_step<I>(
    config: MutationStepConfig<I, UpdateContactTopicsOperation>,
) -> Result<MutationStep<I, UpdateContactTopicsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl UpdateContactTopicsInput {
    fn update_fields(&self) -> Option<Value> {
        let topics = self.topics.as_deref().unwrap_or_default();
        if topics.iter().any(|topic| {
            topic.id.trim().is_empty()
                || !matches!(topic.subscription.as_str(), "opt_in" | "opt_out")
        }) {
            return None;
        }
        Some(json!({"topics":topics}))
    }
}
