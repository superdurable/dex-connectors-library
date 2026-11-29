// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    AutomationReference, BroadcastReference, Client, TemplateReference, WebhookEvent,
    generated_definitions, resource_actions::acknowledged_id, resource_query_parameters::segment,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json};
use std::sync::Arc;

fn null_as_default<'de, D: serde::Deserializer<'de>, T: Deserialize<'de> + Default>(
    decoder: D,
) -> Result<T, D::Error> {
    Ok(Option::<T>::deserialize(decoder)?.unwrap_or_default())
}

/// Delivery acknowledgement containing only the delivered event name.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct EventSendReference {
    /// Registered Resend event name.
    pub event: String,
}
/// Input for duplicateTemplate.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DuplicateTemplateInput {
    /// Identifier of the resource to duplicate.
    #[serde(deserialize_with = "null_as_default")]
    pub id: String,
}
impl DuplicateTemplateInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        Some((format!("/templates/{}/duplicate", segment(&self.id)?), None))
    }
}
/// The duplicateTemplate mutation bound to a Resend client.
pub struct DuplicateTemplateOperation(pub(crate) Arc<Client>);
impl Mutation for DuplicateTemplateOperation {
    type Input = DuplicateTemplateInput;
    type Output = TemplateReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DuplicateTemplate::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "duplicateTemplate",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "duplicated",
            || Ok(()),
            |fields| acknowledged_id(fields).map(|id| TemplateReference { id }),
        )
    }
}
/// Bind duplicateTemplate to a named Resend connection and its branch targets.
pub fn new_duplicate_template_step<I>(
    config: MutationStepConfig<I, DuplicateTemplateOperation>,
) -> Result<MutationStep<I, DuplicateTemplateOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for duplicateAutomation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DuplicateAutomationInput {
    /// Identifier of the resource to duplicate.
    #[serde(deserialize_with = "null_as_default")]
    pub id: String,
}
impl DuplicateAutomationInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        Some((
            format!("/automations/{}/duplicate", segment(&self.id)?),
            None,
        ))
    }
}
/// The duplicateAutomation mutation bound to a Resend client.
pub struct DuplicateAutomationOperation(pub(crate) Arc<Client>);
impl Mutation for DuplicateAutomationOperation {
    type Input = DuplicateAutomationInput;
    type Output = AutomationReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DuplicateAutomation::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "duplicateAutomation",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "duplicated",
            || Ok(()),
            |fields| acknowledged_id(fields).map(|id| AutomationReference { id }),
        )
    }
}
/// Bind duplicateAutomation to a named Resend connection and its branch targets.
pub fn new_duplicate_automation_step<I>(
    config: MutationStepConfig<I, DuplicateAutomationOperation>,
) -> Result<MutationStep<I, DuplicateAutomationOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for duplicateBroadcast.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DuplicateBroadcastInput {
    /// Identifier of the resource to duplicate.
    #[serde(deserialize_with = "null_as_default")]
    pub id: String,
}
impl DuplicateBroadcastInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        Some((
            format!("/broadcasts/{}/duplicate", segment(&self.id)?),
            None,
        ))
    }
}
/// The duplicateBroadcast mutation bound to a Resend client.
pub struct DuplicateBroadcastOperation(pub(crate) Arc<Client>);
impl Mutation for DuplicateBroadcastOperation {
    type Input = DuplicateBroadcastInput;
    type Output = BroadcastReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::DuplicateBroadcast::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "duplicateBroadcast",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "duplicated",
            || Ok(()),
            |fields| acknowledged_id(fields).map(|id| BroadcastReference { id }),
        )
    }
}
/// Bind duplicateBroadcast to a named Resend connection and its branch targets.
pub fn new_duplicate_broadcast_step<I>(
    config: MutationStepConfig<I, DuplicateBroadcastOperation>,
) -> Result<MutationStep<I, DuplicateBroadcastOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for replayWebhookEvent.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReplayWebhookEventInput {
    /// Identifier of the webhook subscription.
    #[serde(deserialize_with = "null_as_default")]
    pub webhook_id: String,
    /// Identifier of the delivery to replay.
    #[serde(deserialize_with = "null_as_default")]
    pub event_id: String,
}
impl ReplayWebhookEventInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        Some((
            format!(
                "/webhooks/{}/events/{}/replay",
                segment(&self.webhook_id)?,
                segment(&self.event_id)?
            ),
            None,
        ))
    }
}
/// The replayWebhookEvent mutation bound to a Resend client.
pub struct ReplayWebhookEventOperation(pub(crate) Arc<Client>);
impl Mutation for ReplayWebhookEventOperation {
    type Input = ReplayWebhookEventInput;
    type Output = WebhookEvent;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::ReplayWebhookEvent::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "replayWebhookEvent",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "replayed",
            || Ok(()),
            |fields| {
                acknowledged_id(fields)?;
                crate::webhooks::decode_webhook_event(fields)
            },
        )
    }
}
/// Bind replayWebhookEvent to a named Resend connection and its branch targets.
pub fn new_replay_webhook_event_step<I>(
    config: MutationStepConfig<I, ReplayWebhookEventOperation>,
) -> Result<MutationStep<I, ReplayWebhookEventOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for sendEvent.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendEventInput {
    /// Registered Resend event name.
    #[serde(deserialize_with = "null_as_default")]
    pub event: String,
    /// Recipient contact identifier, used when email is empty.
    #[serde(deserialize_with = "null_as_default")]
    pub contact_id: String,
    /// Recipient email, used when contact_id is empty.
    #[serde(deserialize_with = "null_as_default")]
    pub email: String,
    /// Optional event fields. An empty map is distinct from an omitted payload.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub payload: Option<Map<String, Value>>,
}
impl SendEventInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.event.trim().is_empty() || self.contact_id.is_empty() == self.email.is_empty() {
            return None;
        }
        let mut body = json!({"event":self.event});
        if self.contact_id.is_empty() {
            body["email"] = json!(self.email);
        } else {
            body["contact_id"] = json!(self.contact_id);
        }
        if let Some(fields) = &self.payload {
            body["payload"] = json!(fields);
        }
        Some((
            "/events/send".to_owned(),
            Some(body.to_string().into_bytes()),
        ))
    }
}
/// The sendEvent mutation bound to a Resend client.
pub struct SendEventOperation(pub(crate) Arc<Client>);
impl Mutation for SendEventOperation {
    type Input = SendEventInput;
    type Output = EventSendReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendEvent::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "sendEvent",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "sent",
            || Ok(()),
            |fields| {
                let event: String = fields.value_or_default("event")?;
                (!event.is_empty()).then_some(EventSendReference { event })
            },
        )
    }
}
/// Bind sendEvent to a named Resend connection and its branch targets.
pub fn new_send_event_step<I>(
    config: MutationStepConfig<I, SendEventOperation>,
) -> Result<MutationStep<I, SendEventOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
