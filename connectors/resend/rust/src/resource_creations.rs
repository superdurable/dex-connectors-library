// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    BroadcastReference, Client, ContactReference, InboxReference, generated_definitions,
    resource_actions::acknowledged_id, resource_query_parameters::segment,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::collections::HashMap;
use std::sync::{Arc, LazyLock};

fn null_as_default<'de, D: serde::Deserializer<'de>, T: Deserialize<'de> + Default>(
    decoder: D,
) -> Result<T, D::Error> {
    Ok(Option::<T>::deserialize(decoder)?.unwrap_or_default())
}

/// Identifier of a newly created suppression.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct SuppressionReference {
    /// Provider identifier of the suppression.
    pub id: String,
}
/// Suppression identifiers returned by one batch addition.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct SuppressionBatch {
    /// Acknowledged suppressions in provider order.
    pub data: Vec<SuppressionReference>,
}
fn same_email(left: &str, right: &str) -> bool {
    left.eq_ignore_ascii_case(right)
        || left
            .chars()
            .map(fold_character)
            .eq(right.chars().map(fold_character))
}

fn fold_character(character: char) -> char {
    static SIMPLE_FOLD: LazyLock<HashMap<char, char>> = LazyLock::new(|| {
        let classes: Vec<&str> = serde_json::from_str(include_str!("unicode-simple-fold.json"))
            .expect("packaged Unicode fold classes");
        let mut map = HashMap::new();
        for group in classes {
            let first = group.chars().next().expect("nonempty fold class");
            for member in group.chars() {
                map.insert(member, first);
            }
        }
        map
    });
    SIMPLE_FOLD.get(&character).copied().unwrap_or(character)
}

/// Input for createContact.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateContactInput {
    /// Contact email address.
    #[serde(deserialize_with = "null_as_default")]
    pub email: String,
    /// Given name.
    #[serde(deserialize_with = "null_as_default")]
    pub first_name: String,
    /// Family name.
    #[serde(deserialize_with = "null_as_default")]
    pub last_name: String,
    /// Global unsubscribe state.
    #[serde(deserialize_with = "null_as_default")]
    pub unsubscribed: bool,
}
impl CreateContactInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if !self.email.contains('@') {
            return None;
        }
        let body = json!({
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "unsubscribed": self.unsubscribed,
        });
        Some(("/contacts".into(), Some(body.to_string().into_bytes())))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let path = format!("/contacts/{}", segment(&self.email).ok_or(())?);
        client.lookup_resource(call, &path, |f| {
            crate::queries::decode_contact(f).filter(|v| !v.id.is_empty() && !v.email.is_empty())
        })?;
        Ok(())
    }
}
/// The createContact mutation bound to a Resend client.
pub struct CreateContactOperation(pub(crate) Arc<Client>);
impl Mutation for CreateContactOperation {
    type Input = CreateContactInput;
    type Output = ContactReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateContact::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createContact",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "created",
            || input.read_back(&self.0, call),
            |fields| acknowledged_id(fields).map(|id| ContactReference { id }),
        )
    }
}
/// Bind createContact to a named Resend connection and its branch targets.
pub fn new_create_contact_step<I>(
    config: MutationStepConfig<I, CreateContactOperation>,
) -> Result<MutationStep<I, CreateContactOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createInbox.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateInboxInput {
    /// Inbox email address.
    #[serde(deserialize_with = "null_as_default")]
    pub email_address: String,
    /// Optional inbox name.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// Optional sender name.
    #[serde(deserialize_with = "null_as_default")]
    pub from_name: String,
    /// Whether receiving address forwarding is enabled.
    #[serde(deserialize_with = "null_as_default")]
    pub forwarding: bool,
}
impl CreateInboxInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if !self.email_address.contains('@') {
            return None;
        }
        let mut body = json!({"email_address":self.email_address,"forwarding":self.forwarding});
        if !self.name.is_empty() {
            body["name"] = json!(self.name);
        }
        if !self.from_name.is_empty() {
            body["from_name"] = json!(self.from_name);
        }
        Some(("/inboxes".into(), Some(body.to_string().into_bytes())))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let path = format!("/inboxes/{}", segment(&self.email_address).ok_or(())?);
        client.lookup_resource(call, &path, |f| {
            crate::inboxes::decode_inbox(f)
                .filter(|v| !v.id.is_empty() && !v.email_address.is_empty())
        })?;
        Ok(())
    }
}
/// The createInbox mutation bound to a Resend client.
pub struct CreateInboxOperation(pub(crate) Arc<Client>);
impl Mutation for CreateInboxOperation {
    type Input = CreateInboxInput;
    type Output = InboxReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateInbox::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createInbox",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "created",
            || input.read_back(&self.0, call),
            |fields| acknowledged_id(fields).map(|id| InboxReference { id }),
        )
    }
}
/// Bind createInbox to a named Resend connection and its branch targets.
pub fn new_create_inbox_step<I>(
    config: MutationStepConfig<I, CreateInboxOperation>,
) -> Result<MutationStep<I, CreateInboxOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createSuppression.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateSuppressionInput {
    /// Address to suppress.
    #[serde(deserialize_with = "null_as_default")]
    pub email: String,
}
impl CreateSuppressionInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.email.trim().is_empty() {
            return None;
        }
        Some((
            "/suppressions".into(),
            Some(json!({"email":self.email}).to_string().into_bytes()),
        ))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let path = format!("/suppressions/{}", segment(&self.email).ok_or(())?);
        client.lookup_resource(call, &path, |f| {
            crate::contacts::decode_suppression(f)
                .filter(|v| !v.id.is_empty() && !v.email.is_empty())
        })?;
        Ok(())
    }
}
/// The createSuppression mutation bound to a Resend client.
pub struct CreateSuppressionOperation(pub(crate) Arc<Client>);
impl Mutation for CreateSuppressionOperation {
    type Input = CreateSuppressionInput;
    type Output = SuppressionReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateSuppression::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createSuppression",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "created",
            || input.read_back(&self.0, call),
            |fields| acknowledged_id(fields).map(|id| SuppressionReference { id }),
        )
    }
}
/// Bind createSuppression to a named Resend connection and its branch targets.
pub fn new_create_suppression_step<I>(
    config: MutationStepConfig<I, CreateSuppressionOperation>,
) -> Result<MutationStep<I, CreateSuppressionOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for batchAddSuppressions.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BatchAddSuppressionsInput {
    /// One through 100 nonblank addresses to suppress.
    #[serde(deserialize_with = "null_as_default")]
    pub emails: Vec<String>,
}
impl BatchAddSuppressionsInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if !(1..=100).contains(&self.emails.len())
            || self.emails.iter().any(|email| email.trim().is_empty())
        {
            return None;
        }
        Some((
            "/suppressions/batch/add".into(),
            Some(json!({"emails":self.emails}).to_string().into_bytes()),
        ))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        for email in &self.emails {
            let path = format!("/suppressions/{}", segment(email).ok_or(())?);
            let result = client.lookup_resource(call, &path, |f| {
                crate::contacts::decode_suppression(f)
                    .filter(|v| !v.email.is_empty() && !v.id.is_empty())
            })?;
            if !result.is_some_and(|v| same_email(&v.email, email)) {
                break;
            }
        }
        Ok(())
    }
}
/// The batchAddSuppressions mutation bound to a Resend client.
pub struct BatchAddSuppressionsOperation(pub(crate) Arc<Client>);
impl Mutation for BatchAddSuppressionsOperation {
    type Input = BatchAddSuppressionsInput;
    type Output = SuppressionBatch;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::BatchAddSuppressions::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "batchAddSuppressions",
                "defect",
                FailureKind::Validation,
                "invalid Resend write input",
            );
        };
        self.0.limited_write(
            call,
            &self.definition(),
            request,
            "added",
            || input.read_back(&self.0, call),
            |fields| {
                let data = fields.records("data", true, |row| {
                    acknowledged_id(row).map(|id| SuppressionReference { id })
                })?;
                (!data.is_empty()).then_some(SuppressionBatch { data })
            },
        )
    }
}
/// Bind batchAddSuppressions to a named Resend connection and its branch targets.
pub fn new_batch_add_suppressions_step<I>(
    config: MutationStepConfig<I, BatchAddSuppressionsOperation>,
) -> Result<MutationStep<I, BatchAddSuppressionsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for sendBroadcast.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendBroadcastInput {
    /// Broadcast identifier.
    #[serde(deserialize_with = "null_as_default")]
    pub id: String,
    /// Optional RFC 3339 schedule. Empty selects immediate delivery.
    #[serde(deserialize_with = "null_as_default")]
    pub scheduled_at: String,
}
impl SendBroadcastInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        let body = if self.scheduled_at.is_empty() {
            None
        } else {
            Some(
                crate::resource_updates::schedule_fields(&self.scheduled_at)?
                    .to_string()
                    .into_bytes(),
            )
        };
        Some((format!("/broadcasts/{}/send", segment(&self.id)?), body))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let path = format!("/broadcasts/{}", segment(&self.id).ok_or(())?);
        client.lookup_resource(call, &path, |f| {
            crate::queries::decode_broadcast(f).filter(|v| v.id == self.id)
        })?;
        Ok(())
    }
}
/// The sendBroadcast mutation bound to a Resend client.
pub struct SendBroadcastOperation(pub(crate) Arc<Client>);
impl Mutation for SendBroadcastOperation {
    type Input = SendBroadcastInput;
    type Output = BroadcastReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendBroadcast::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "sendBroadcast",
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
            || input.read_back(&self.0, call),
            |fields| {
                acknowledged_id(fields)
                    .filter(|id| id == &input.id)
                    .map(|id| BroadcastReference { id })
            },
        )
    }
}
/// Bind sendBroadcast to a named Resend connection and its branch targets.
pub fn new_send_broadcast_step<I>(
    config: MutationStepConfig<I, SendBroadcastOperation>,
) -> Result<MutationStep<I, SendBroadcastOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
