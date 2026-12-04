// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions, provider_fields::ProviderFields,
    resource_query_parameters::segment,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::Arc;

fn deletion_fields(
    fields: &ProviderFields,
    key: &str,
    require_deleted: bool,
) -> Option<(String, bool)> {
    let identifier: String = fields.value_or_default(key)?;
    let deleted: bool = fields.value_or_default("deleted")?;
    (!identifier.is_empty() && (deleted || !require_deleted)).then_some((identifier, deleted))
}

/// Wire fields for DeleteContactInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteContactInput {
    /// IDOrEmail is the contact ID or email address.
    #[serde(rename = "idOrEmail")]
    pub id_or_email: String,
}

/// Wire fields for DeletedContact.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedContact {
    /// Identifier acknowledged by Resend.
    pub contact: String,
    /// Whether Resend acknowledged the deletion.
    pub deleted: bool,
}
/// The deleteContact mutation bound to a Resend connection.
pub struct DeleteContactOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteContactOperation {
    type Input = DeleteContactInput;
    type Output = DeletedContact;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteContact::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteContact",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteContact", &path, |fields| {
            let (contact, deleted) = deletion_fields(fields, "contact", true)?;
            Some(DeletedContact { contact, deleted })
        })
    }
}
impl DeleteContactInput {
    fn route(&self) -> Option<String> {
        Some(format!("/contacts/{}", segment(&self.id_or_email)?))
    }
}
/// Bind deleteContact to a named Resend connection and branch targets.
pub fn new_delete_contact_step<I>(
    config: MutationStepConfig<I, DeleteContactOperation>,
) -> Result<MutationStep<I, DeleteContactOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteDomainInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteDomainInput {
    /// ID is the domain ID.
    pub id: String,
}

/// Wire fields for DeletedDomain.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedDomain {
    /// Identifier acknowledged by Resend.
    pub id: String,
    /// Whether Resend acknowledged the deletion.
    pub deleted: bool,
}
/// The deleteDomain mutation bound to a Resend connection.
pub struct DeleteDomainOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteDomainOperation {
    type Input = DeleteDomainInput;
    type Output = DeletedDomain;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteDomain::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteDomain",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteDomain", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedDomain { id, deleted })
        })
    }
}
impl DeleteDomainInput {
    fn route(&self) -> Option<String> {
        Some(format!("/domains/{}", segment(&self.id)?))
    }
}
/// Bind deleteDomain to a named Resend connection and branch targets.
pub fn new_delete_domain_step<I>(
    config: MutationStepConfig<I, DeleteDomainOperation>,
) -> Result<MutationStep<I, DeleteDomainOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteTopicInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteTopicInput {
    /// ID is the topic ID.
    pub id: String,
}

/// Wire fields for DeletedTopic.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedTopic {
    /// ID is the deleted topic ID.
    pub id: String,
    /// Deleted confirms that deletion succeeded.
    pub deleted: bool,
}
/// The deleteTopic mutation bound to a Resend connection.
pub struct DeleteTopicOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteTopicOperation {
    type Input = DeleteTopicInput;
    type Output = DeletedTopic;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteTopic::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteTopic",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteTopic", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedTopic { id, deleted })
        })
    }
}
impl DeleteTopicInput {
    fn route(&self) -> Option<String> {
        Some(format!("/topics/{}", segment(&self.id)?))
    }
}
/// Bind deleteTopic to a named Resend connection and branch targets.
pub fn new_delete_topic_step<I>(
    config: MutationStepConfig<I, DeleteTopicOperation>,
) -> Result<MutationStep<I, DeleteTopicOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteSegmentInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteSegmentInput {
    /// ID is the segment ID.
    pub id: String,
}

/// Wire fields for DeletedSegment.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedSegment {
    /// ID is the deleted segment ID.
    pub id: String,
    /// Deleted confirms that deletion succeeded.
    pub deleted: bool,
}
/// The deleteSegment mutation bound to a Resend connection.
pub struct DeleteSegmentOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteSegmentOperation {
    type Input = DeleteSegmentInput;
    type Output = DeletedSegment;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteSegment::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteSegment",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteSegment", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedSegment { id, deleted })
        })
    }
}
impl DeleteSegmentInput {
    fn route(&self) -> Option<String> {
        Some(format!("/segments/{}", segment(&self.id)?))
    }
}
/// Bind deleteSegment to a named Resend connection and branch targets.
pub fn new_delete_segment_step<I>(
    config: MutationStepConfig<I, DeleteSegmentOperation>,
) -> Result<MutationStep<I, DeleteSegmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteContactPropertyInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteContactPropertyInput {
    /// ID is the property ID.
    pub id: String,
}

/// Wire fields for DeletedContactProperty.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedContactProperty {
    /// ID is the deleted property ID.
    pub id: String,
    /// Deleted confirms that deletion succeeded.
    pub deleted: bool,
}
/// The deleteContactProperty mutation bound to a Resend connection.
pub struct DeleteContactPropertyOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteContactPropertyOperation {
    type Input = DeleteContactPropertyInput;
    type Output = DeletedContactProperty;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteContactProperty::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteContactProperty",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0
            .delete(call, "deleteContactProperty", &path, |fields| {
                let (id, deleted) = deletion_fields(fields, "id", true)?;
                Some(DeletedContactProperty { id, deleted })
            })
    }
}
impl DeleteContactPropertyInput {
    fn route(&self) -> Option<String> {
        Some(format!("/contact-properties/{}", segment(&self.id)?))
    }
}
/// Bind deleteContactProperty to a named Resend connection and branch targets.
pub fn new_delete_contact_property_step<I>(
    config: MutationStepConfig<I, DeleteContactPropertyOperation>,
) -> Result<MutationStep<I, DeleteContactPropertyOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteBroadcastInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteBroadcastInput {
    /// ID is the draft broadcast ID.
    pub id: String,
}

/// Wire fields for DeletedBroadcast.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedBroadcast {
    /// ID is the deleted broadcast ID.
    pub id: String,
    /// Deleted confirms that deletion succeeded.
    pub deleted: bool,
}
/// The deleteBroadcast mutation bound to a Resend connection.
pub struct DeleteBroadcastOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteBroadcastOperation {
    type Input = DeleteBroadcastInput;
    type Output = DeletedBroadcast;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteBroadcast::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteBroadcast",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteBroadcast", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedBroadcast { id, deleted })
        })
    }
}
impl DeleteBroadcastInput {
    fn route(&self) -> Option<String> {
        Some(format!("/broadcasts/{}", segment(&self.id)?))
    }
}
/// Bind deleteBroadcast to a named Resend connection and branch targets.
pub fn new_delete_broadcast_step<I>(
    config: MutationStepConfig<I, DeleteBroadcastOperation>,
) -> Result<MutationStep<I, DeleteBroadcastOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteTemplateInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteTemplateInput {
    /// ID is the template ID or alias.
    pub id: String,
}

/// Wire fields for DeletedTemplate.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedTemplate {
    /// ID is the deleted template ID.
    pub id: String,
    /// Deleted confirms the deletion.
    pub deleted: bool,
}
/// The deleteTemplate mutation bound to a Resend connection.
pub struct DeleteTemplateOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteTemplateOperation {
    type Input = DeleteTemplateInput;
    type Output = DeletedTemplate;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteTemplate::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteTemplate",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteTemplate", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedTemplate { id, deleted })
        })
    }
}
impl DeleteTemplateInput {
    fn route(&self) -> Option<String> {
        Some(format!("/templates/{}", segment(&self.id)?))
    }
}
/// Bind deleteTemplate to a named Resend connection and branch targets.
pub fn new_delete_template_step<I>(
    config: MutationStepConfig<I, DeleteTemplateOperation>,
) -> Result<MutationStep<I, DeleteTemplateOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteSuppressionInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteSuppressionInput {
    /// Suppression is the ID or email address.
    pub suppression: String,
}

/// Wire fields for DeletedSuppression.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedSuppression {
    /// ID is the removed suppression ID.
    pub id: String,
    /// Deleted confirms removal.
    pub deleted: bool,
}
/// The deleteSuppression mutation bound to a Resend connection.
pub struct DeleteSuppressionOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteSuppressionOperation {
    type Input = DeleteSuppressionInput;
    type Output = DeletedSuppression;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteSuppression::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteSuppression",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteSuppression", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedSuppression { id, deleted })
        })
    }
}
impl DeleteSuppressionInput {
    fn route(&self) -> Option<String> {
        Some(format!("/suppressions/{}", segment(&self.suppression)?))
    }
}
/// Bind deleteSuppression to a named Resend connection and branch targets.
pub fn new_delete_suppression_step<I>(
    config: MutationStepConfig<I, DeleteSuppressionOperation>,
) -> Result<MutationStep<I, DeleteSuppressionOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteWebhookInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteWebhookInput {
    /// ID is the webhook ID.
    pub id: String,
}

/// Wire fields for DeletedWebhook.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedWebhook {
    /// ID is the removed webhook ID.
    pub id: String,
    /// Deleted confirms removal.
    pub deleted: bool,
}
/// The deleteWebhook mutation bound to a Resend connection.
pub struct DeleteWebhookOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteWebhookOperation {
    type Input = DeleteWebhookInput;
    type Output = DeletedWebhook;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteWebhook::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteWebhook",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteWebhook", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedWebhook { id, deleted })
        })
    }
}
impl DeleteWebhookInput {
    fn route(&self) -> Option<String> {
        Some(format!("/webhooks/{}", segment(&self.id)?))
    }
}
/// Bind deleteWebhook to a named Resend connection and branch targets.
pub fn new_delete_webhook_step<I>(
    config: MutationStepConfig<I, DeleteWebhookOperation>,
) -> Result<MutationStep<I, DeleteWebhookOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteEventInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteEventInput {
    /// Identifier is the event ID or name.
    pub identifier: String,
}

/// Wire fields for DeletedEvent.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedEvent {
    /// ID is the removed event ID.
    pub id: String,
    /// Deleted confirms removal.
    pub deleted: bool,
}
/// The deleteEvent mutation bound to a Resend connection.
pub struct DeleteEventOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteEventOperation {
    type Input = DeleteEventInput;
    type Output = DeletedEvent;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteEvent::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteEvent",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteEvent", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedEvent { id, deleted })
        })
    }
}
impl DeleteEventInput {
    fn route(&self) -> Option<String> {
        Some(format!("/events/{}", segment(&self.identifier)?))
    }
}
/// Bind deleteEvent to a named Resend connection and branch targets.
pub fn new_delete_event_step<I>(
    config: MutationStepConfig<I, DeleteEventOperation>,
) -> Result<MutationStep<I, DeleteEventOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteAutomationInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteAutomationInput {
    /// ID is the automation ID.
    pub id: String,
}

/// Wire fields for DeletedAutomation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedAutomation {
    /// ID is the removed automation ID.
    pub id: String,
    /// Deleted confirms removal.
    pub deleted: bool,
}
/// The deleteAutomation mutation bound to a Resend connection.
pub struct DeleteAutomationOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteAutomationOperation {
    type Input = DeleteAutomationInput;
    type Output = DeletedAutomation;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteAutomation::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteAutomation",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteAutomation", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedAutomation { id, deleted })
        })
    }
}
impl DeleteAutomationInput {
    fn route(&self) -> Option<String> {
        Some(format!("/automations/{}", segment(&self.id)?))
    }
}
/// Bind deleteAutomation to a named Resend connection and branch targets.
pub fn new_delete_automation_step<I>(
    config: MutationStepConfig<I, DeleteAutomationOperation>,
) -> Result<MutationStep<I, DeleteAutomationOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteInboxInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteInboxInput {
    /// ID is the inbox ID or email address.
    pub id: String,
}

/// Wire fields for DeletedInbox.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedInbox {
    /// ID is the removed inbox ID.
    pub id: String,
    /// Deleted confirms removal.
    pub deleted: bool,
}
/// The deleteInbox mutation bound to a Resend connection.
pub struct DeleteInboxOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteInboxOperation {
    type Input = DeleteInboxInput;
    type Output = DeletedInbox;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteInbox::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteInbox",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteInbox", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedInbox { id, deleted })
        })
    }
}
impl DeleteInboxInput {
    fn route(&self) -> Option<String> {
        Some(format!("/inboxes/{}", segment(&self.id)?))
    }
}
/// Bind deleteInbox to a named Resend connection and branch targets.
pub fn new_delete_inbox_step<I>(
    config: MutationStepConfig<I, DeleteInboxOperation>,
) -> Result<MutationStep<I, DeleteInboxOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteInboxLabelInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteInboxLabelInput {
    /// InboxID is the inbox ID or email address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// LabelID is the label ID.
    #[serde(rename = "labelId")]
    pub label_id: String,
}

/// Wire fields for DeletedInboxLabel.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedInboxLabel {
    /// ID is the removed label ID.
    pub id: String,
    /// Deleted confirms removal.
    pub deleted: bool,
}
/// The deleteInboxLabel mutation bound to a Resend connection.
pub struct DeleteInboxLabelOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteInboxLabelOperation {
    type Input = DeleteInboxLabelInput;
    type Output = DeletedInboxLabel;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteInboxLabel::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteInboxLabel",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteInboxLabel", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedInboxLabel { id, deleted })
        })
    }
}
impl DeleteInboxLabelInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/labels/{}",
            segment(&self.inbox_id)?,
            segment(&self.label_id)?
        ))
    }
}
/// Bind deleteInboxLabel to a named Resend connection and branch targets.
pub fn new_delete_inbox_label_step<I>(
    config: MutationStepConfig<I, DeleteInboxLabelOperation>,
) -> Result<MutationStep<I, DeleteInboxLabelOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteInboxThreadInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteInboxThreadInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// ThreadID is the thread ID.
    #[serde(rename = "threadId")]
    pub thread_id: String,
}

/// Wire fields for DeletedInboxThread.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedInboxThread {
    /// ID is the thread ID.
    pub id: String,
    /// Deleted is true when this call moved the thread.
    pub deleted: bool,
}
/// The deleteInboxThread mutation bound to a Resend connection.
pub struct DeleteInboxThreadOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteInboxThreadOperation {
    type Input = DeleteInboxThreadInput;
    type Output = DeletedInboxThread;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteInboxThread::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteInboxThread",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteInboxThread", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", false)?;
            Some(DeletedInboxThread { id, deleted })
        })
    }
}
impl DeleteInboxThreadInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/threads/{}",
            segment(&self.inbox_id)?,
            segment(&self.thread_id)?
        ))
    }
}
/// Bind deleteInboxThread to a named Resend connection and branch targets.
pub fn new_delete_inbox_thread_step<I>(
    config: MutationStepConfig<I, DeleteInboxThreadOperation>,
) -> Result<MutationStep<I, DeleteInboxThreadOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Wire fields for DeleteInboxDraftInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteInboxDraftInput {
    /// InboxID is the inbox ID or address.
    #[serde(rename = "inboxId")]
    pub inbox_id: String,
    /// DraftID is the draft ID.
    #[serde(rename = "draftId")]
    pub draft_id: String,
}

/// Wire fields for DeletedInboxDraft.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedInboxDraft {
    /// ID is the removed draft ID.
    pub id: String,
    /// Deleted confirms removal.
    pub deleted: bool,
}
/// The deleteInboxDraft mutation bound to a Resend connection.
pub struct DeleteInboxDraftOperation(pub(crate) Arc<Client>);
impl Mutation for DeleteInboxDraftOperation {
    type Input = DeleteInboxDraftInput;
    type Output = DeletedInboxDraft;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DeleteInboxDraft::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.route() else {
            return crate::mutation_failure(
                "deleteInboxDraft",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.delete(call, "deleteInboxDraft", &path, |fields| {
            let (id, deleted) = deletion_fields(fields, "id", true)?;
            Some(DeletedInboxDraft { id, deleted })
        })
    }
}
impl DeleteInboxDraftInput {
    fn route(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/drafts/{}",
            segment(&self.inbox_id)?,
            segment(&self.draft_id)?
        ))
    }
}
/// Bind deleteInboxDraft to a named Resend connection and branch targets.
pub fn new_delete_inbox_draft_step<I>(
    config: MutationStepConfig<I, DeleteInboxDraftOperation>,
) -> Result<MutationStep<I, DeleteInboxDraftOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Resend wire fields for BatchRemoveSuppressionsInput.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct BatchRemoveSuppressionsInput {
    /// Select suppressions by email address.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub emails: Option<Vec<String>>,
    /// Select suppressions by provider ID.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub ids: Option<Vec<String>>,
}

/// Resend wire fields for RemovedSuppressionBatch.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct RemovedSuppressionBatch {
    /// Removal acknowledgements in provider order.
    pub data: Vec<DeletedSuppression>,
}

impl BatchRemoveSuppressionsInput {
    fn fields(&self) -> Option<Value> {
        let (key, values) = match (
            self.emails.as_deref().unwrap_or_default(),
            self.ids.as_deref().unwrap_or_default(),
        ) {
            ([], ids) if !ids.is_empty() => ("ids", ids),
            (emails, []) if !emails.is_empty() => ("emails", emails),
            _ => return None,
        };
        (values.len() <= 100 && values.iter().all(|v| !v.trim().is_empty()))
            .then(|| json!({key:values}))
    }
}

/// The batchRemoveSuppressions mutation bound to a Resend client.
pub struct BatchRemoveSuppressionsOperation(pub(crate) Arc<Client>);
impl Mutation for BatchRemoveSuppressionsOperation {
    type Input = BatchRemoveSuppressionsInput;
    type Output = RemovedSuppressionBatch;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::BatchRemoveSuppressions::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let invalid = || {
            crate::mutation_failure(
                "batchRemoveSuppressions",
                "defect",
                FailureKind::Validation,
                "invalid Resend fields or identifier",
            )
        };

        let Some(body) = input.fields() else {
            return invalid();
        };
        let response = self.0.resource_response(
            call,
            "POST",
            "/suppressions/batch/remove",
            Some(body.to_string().into_bytes()),
            None,
        );
        self.0.finish_mutation(
            "batchRemoveSuppressions",
            response,
            "removed",
            false,
            |fields| {
                let data = fields.records("data", true, |row| {
                    let (id, deleted) = deletion_fields(row, "id", true)?;
                    Some(DeletedSuppression { id, deleted })
                })?;
                (!data.is_empty()).then_some(RemovedSuppressionBatch { data })
            },
        )
    }
}
/// Bind batchRemoveSuppressions to a Resend connection and its branch targets.
pub fn new_batch_remove_suppressions_step<I>(
    config: MutationStepConfig<I, BatchRemoveSuppressionsOperation>,
) -> Result<MutationStep<I, BatchRemoveSuppressionsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
