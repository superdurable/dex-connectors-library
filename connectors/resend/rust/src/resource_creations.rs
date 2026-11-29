// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    AutomationConnection, AutomationReference, AutomationStep, BroadcastReference, Client,
    ContactPropertyReference, ContactReference, DomainClaim, DomainReference, EventReference,
    InboxLabelReference, InboxReference, SegmentReference, TemplateReference, TemplateVariable,
    TopicReference, WebhookReference, generated_definitions, provider_fields::ProviderFields,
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
fn same_folded_text(left: &str, right: &str) -> bool {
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
            if !result.is_some_and(|v| same_folded_text(&v.email, email)) {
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

/// Input for createDomain.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateDomainInput {
    /// Name is the DNS domain name to register.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
}
impl CreateDomainInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        valid_domain_name(&self.name)
            .then(|| creation_request("/domains", json!({"name":self.name})))
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        if let Some((domains, more)) = client.lookup_resource(call, "/domains", |fields| {
            crate::queries::decode_page(fields, crate::queries::decode_domain)
        })? && more
            && !domains
                .iter()
                .any(|domain| !domain.id.is_empty() && same_folded_text(&domain.name, &self.name))
        {
            return Err(());
        }
        Ok(())
    }
}

/// The createDomain mutation bound to a Resend client.
pub struct CreateDomainOperation(pub(crate) Arc<Client>);
impl Mutation for CreateDomainOperation {
    type Input = CreateDomainInput;
    type Output = DomainReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateDomain::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createDomain",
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
            |fields| acknowledged_id(fields).map(|id| DomainReference { id }),
        )
    }
}
/// Bind createDomain to a named Resend connection and its branch targets.
pub fn new_create_domain_step<I>(
    config: MutationStepConfig<I, CreateDomainOperation>,
) -> Result<MutationStep<I, CreateDomainOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createDomainClaim.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateDomainClaimInput {
    /// Name is the DNS domain to claim.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// Region is a Resend sending region; blank uses the provider default.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub region: String,
    /// CustomReturnPath is the optional Return-Path subdomain.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub custom_return_path: String,
    /// OpenTracking controls open tracking when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub open_tracking: Option<bool>,
    /// ClickTracking controls click tracking when non-nil.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub click_tracking: Option<bool>,
    /// TrackingSubdomain is the optional tracking DNS label.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub tracking_subdomain: String,
}
impl CreateDomainClaimInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if !valid_domain_name(&self.name)
            || !matches!(
                self.region.as_str(),
                "" | "us-east-1" | "eu-west-1" | "sa-east-1" | "ap-northeast-1"
            )
        {
            return None;
        }
        let mut fields = json!({"name":self.name});
        if !self.region.is_empty() {
            fields["region"] = json!(self.region);
        }
        if !self.custom_return_path.is_empty() {
            fields["custom_return_path"] = json!(self.custom_return_path);
        }
        if !self.tracking_subdomain.is_empty() {
            fields["tracking_subdomain"] = json!(self.tracking_subdomain);
        }
        if let Some(tracking) = self.open_tracking {
            fields["open_tracking"] = json!(tracking);
        }
        if let Some(tracking) = self.click_tracking {
            fields["click_tracking"] = json!(tracking);
        }
        Some(creation_request("/domains/claim", fields))
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let Some((domains, more)) = client.lookup_resource(call, "/domains", |fields| {
            crate::queries::decode_page(fields, crate::queries::decode_domain)
        })?
        else {
            return Ok(());
        };
        if let Some(domain) = domains
            .into_iter()
            .find(|domain| same_folded_text(&domain.name, &self.name))
        {
            let path = format!("/domains/{}/claim", segment(&domain.id).ok_or(())?);
            client.lookup_resource(call, &path, decode_created_claim)?;
        } else if more {
            return Err(());
        }
        Ok(())
    }
}

/// The createDomainClaim mutation bound to a Resend client.
pub struct CreateDomainClaimOperation(pub(crate) Arc<Client>);
impl Mutation for CreateDomainClaimOperation {
    type Input = CreateDomainClaimInput;
    type Output = DomainClaim;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateDomainClaim::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createDomainClaim",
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
            decode_created_claim,
        )
    }
}
/// Bind createDomainClaim to a named Resend connection and its branch targets.
pub fn new_create_domain_claim_step<I>(
    config: MutationStepConfig<I, CreateDomainClaimOperation>,
) -> Result<MutationStep<I, CreateDomainClaimOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createInboxLabel.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateInboxLabelInput {
    /// InboxID is the inbox ID or email address.
    #[serde(deserialize_with = "null_as_default")]
    pub inbox_id: String,
    /// Name is unique within the inbox, ignoring case.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// Color is optional #RRGGBB; blank uses Resend's palette.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub color: String,
}
impl CreateInboxLabelInput {
    fn path(&self) -> Option<String> {
        Some(format!("/inboxes/{}/labels", segment(&self.inbox_id)?))
    }

    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.name.trim().is_empty() {
            return None;
        }
        let mut fields = json!({"name":self.name});
        if !self.color.is_empty() {
            let color = self.color.strip_prefix('#')?;
            if color.len() != 6 || !color.bytes().all(|c| c.is_ascii_hexdigit()) {
                return None;
            }
            fields["color"] = json!(self.color);
        }
        Some(creation_request(&self.path()?, fields))
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        client.lookup_resource(
            call,
            &self.path().ok_or(())?,
            crate::inboxes::decode_inbox_label_list,
        )?;
        Ok(())
    }
}

/// The createInboxLabel mutation bound to a Resend client.
pub struct CreateInboxLabelOperation(pub(crate) Arc<Client>);
impl Mutation for CreateInboxLabelOperation {
    type Input = CreateInboxLabelInput;
    type Output = InboxLabelReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateInboxLabel::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createInboxLabel",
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
            |fields| acknowledged_id(fields).map(|id| InboxLabelReference { id }),
        )
    }
}
/// Bind createInboxLabel to a named Resend connection and its branch targets.
pub fn new_create_inbox_label_step<I>(
    config: MutationStepConfig<I, CreateInboxLabelOperation>,
) -> Result<MutationStep<I, CreateInboxLabelOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createSegment.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateSegmentInput {
    /// Name is the segment name.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
}
impl CreateSegmentInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        (!self.name.trim().is_empty())
            .then(|| creation_request("/segments", json!({"name":self.name})))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        scan_collection(
            client,
            call,
            "/segments",
            crate::queries::decode_segment,
            |segment| &segment.id,
            |segment| same_folded_text(&segment.name, &self.name),
        )
    }
}

/// The createSegment mutation bound to a Resend client.
pub struct CreateSegmentOperation(pub(crate) Arc<Client>);
impl Mutation for CreateSegmentOperation {
    type Input = CreateSegmentInput;
    type Output = SegmentReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateSegment::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createSegment",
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
            |fields| acknowledged_id(fields).map(|id| SegmentReference { id }),
        )
    }
}
/// Bind createSegment to a named Resend connection and its branch targets.
pub fn new_create_segment_step<I>(
    config: MutationStepConfig<I, CreateSegmentOperation>,
) -> Result<MutationStep<I, CreateSegmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createTopic.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTopicInput {
    /// Name is the topic name, up to 50 characters.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// DefaultSubscription is opt_in or opt_out.
    #[serde(deserialize_with = "null_as_default")]
    pub default_subscription: String,
    /// Description is optional text, up to 200 characters.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub description: String,
    /// Visibility is public or private; blank uses Resend's private default.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub visibility: String,
}
impl CreateTopicInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.name.trim().is_empty()
            || self.name.len() > 50
            || self.description.len() > 200
            || !matches!(self.visibility.as_str(), "" | "public" | "private")
            || !matches!(self.default_subscription.as_str(), "opt_in" | "opt_out")
        {
            return None;
        }
        let mut fields = json!({"name":self.name,"default_subscription":self.default_subscription});
        if !self.description.is_empty() {
            fields["description"] = json!(self.description);
        }
        if !self.visibility.is_empty() {
            fields["visibility"] = json!(self.visibility);
        }
        Some(creation_request("/topics", fields))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        scan_collection(
            client,
            call,
            "/topics",
            crate::queries::decode_topic,
            |topic| &topic.id,
            |topic| same_folded_text(&topic.name, &self.name),
        )
    }
}

/// The createTopic mutation bound to a Resend client.
pub struct CreateTopicOperation(pub(crate) Arc<Client>);
impl Mutation for CreateTopicOperation {
    type Input = CreateTopicInput;
    type Output = TopicReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateTopic::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createTopic",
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
            |fields| acknowledged_id(fields).map(|id| TopicReference { id }),
        )
    }
}
/// Bind createTopic to a named Resend connection and its branch targets.
pub fn new_create_topic_step<I>(
    config: MutationStepConfig<I, CreateTopicOperation>,
) -> Result<MutationStep<I, CreateTopicOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createContactProperty.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateContactPropertyInput {
    /// Key is an alphanumeric or underscore identifier, at most 50 characters.
    #[serde(deserialize_with = "null_as_default")]
    pub key: String,
    /// Type is string or number and is immutable after creation.
    #[serde(deserialize_with = "null_as_default")]
    pub r#type: String,
    /// FallbackValue is an optional string or number matching Type.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub fallback_value: Option<serde_json::Value>,
}
impl CreateContactPropertyInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.key.is_empty()
            || self.key.len() > 50
            || !self
                .key
                .bytes()
                .all(|c| c.is_ascii_alphanumeric() || c == b'_')
            || !matches!(self.r#type.as_str(), "string" | "number")
        {
            return None;
        }
        let mut fields = json!({"key":self.key,"type":self.r#type});
        if let Some(fallback) = self
            .fallback_value
            .as_ref()
            .filter(|value| !value.is_null())
        {
            if !(fallback.is_string() && self.r#type == "string"
                || fallback.is_number() && self.r#type == "number")
            {
                return None;
            }
            fields["fallback_value"] =
                crate::contact_property_queries::untyped_json(fallback.clone())?;
        }
        Some(creation_request("/contact-properties", fields))
    }
    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        scan_collection(
            client,
            call,
            "/contact-properties",
            crate::contact_property_queries::decode_contact_property,
            |property| &property.id,
            |property| property.key == self.key,
        )
    }
}

/// The createContactProperty mutation bound to a Resend client.
pub struct CreateContactPropertyOperation(pub(crate) Arc<Client>);
impl Mutation for CreateContactPropertyOperation {
    type Input = CreateContactPropertyInput;
    type Output = ContactPropertyReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateContactProperty::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createContactProperty",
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
            |fields| acknowledged_id(fields).map(|id| ContactPropertyReference { id }),
        )
    }
}
/// Bind createContactProperty to a named Resend connection and its branch targets.
pub fn new_create_contact_property_step<I>(
    config: MutationStepConfig<I, CreateContactPropertyOperation>,
) -> Result<MutationStep<I, CreateContactPropertyOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

fn creation_request(path: &str, body: serde_json::Value) -> (String, Option<Vec<u8>>) {
    (path.to_owned(), Some(body.to_string().into_bytes()))
}

fn valid_domain_name(name: &str) -> bool {
    !name.trim().is_empty() && !name.contains([' ', '/', '\t', '\n'])
}

fn decode_created_claim(fields: &ProviderFields) -> Option<DomainClaim> {
    crate::account_reads::decode_domain_claim(fields)
        .filter(|claim| !claim.id.is_empty() && !claim.name.is_empty())
}

fn scan_collection<Row>(
    client: &Client,
    call: &Call<'_>,
    path: &str,
    decode: impl Fn(&ProviderFields) -> Option<Row>,
    identifier: impl Fn(&Row) -> &str,
    mut matches: impl FnMut(&Row) -> bool,
) -> Result<(), ()> {
    scan_collection_details(client, call, path, decode, identifier, |row| {
        Ok(matches(row))
    })
}

fn scan_collection_details<Row>(
    client: &Client,
    call: &Call<'_>,
    path: &str,
    decode: impl Fn(&ProviderFields) -> Option<Row>,
    identifier: impl Fn(&Row) -> &str,
    mut matches: impl FnMut(&Row) -> Result<bool, ()>,
) -> Result<(), ()> {
    let mut page = crate::PageInput {
        limit: 100,
        after: String::new(),
    };
    for _ in 0..100 {
        let query = crate::queries::page_query(&page, false).ok_or(())?;
        let (rows, more) = client
            .lookup_resource(call, &format!("{path}{query}"), |fields| {
                crate::queries::decode_page(fields, &decode)
            })?
            .ok_or(())?;
        for row in &rows {
            if matches(row)? {
                return Ok(());
            }
        }
        if !more {
            return Ok(());
        }
        let next = identifier(rows.last().ok_or(())?);
        if next == page.after {
            return Err(());
        }
        page.after = next.to_owned();
    }
    Err(())
}

/// Input for createWebhook.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateWebhookInput {
    /// Endpoint is the publicly reachable HTTPS receiver URL.
    #[serde(deserialize_with = "null_as_default")]
    pub endpoint: String,
    /// Events contains the event types to deliver.
    #[serde(deserialize_with = "null_as_default")]
    pub events: Vec<String>,
}
impl CreateWebhookInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        (self.endpoint.starts_with("https://")
            && !self.events.is_empty()
            && self.events.iter().all(|event| !event.trim().is_empty()))
        .then(|| {
            creation_request(
                "/webhooks",
                json!({"endpoint":self.endpoint,"events":self.events}),
            )
        })
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let mut has_identified_match = false;
        scan_collection(
            client,
            call,
            "/webhooks",
            crate::webhooks::decode_webhook,
            |row| &row.id,
            |row| {
                if row.endpoint != self.endpoint || row.events != self.events {
                    return false;
                }
                if has_identified_match {
                    return true;
                }
                has_identified_match = !row.id.is_empty();
                false
            },
        )
    }
}

/// The createWebhook mutation bound to a Resend client.
pub struct CreateWebhookOperation(pub(crate) Arc<Client>);
impl Mutation for CreateWebhookOperation {
    type Input = CreateWebhookInput;
    type Output = WebhookReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateWebhook::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createWebhook",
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
            |fields| acknowledged_id(fields).map(|id| WebhookReference { id }),
        )
    }
}
/// Bind createWebhook to a named Resend connection and its branch targets.
pub fn new_create_webhook_step<I>(
    config: MutationStepConfig<I, CreateWebhookOperation>,
) -> Result<MutationStep<I, CreateWebhookOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createEvent.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateEventInput {
    /// Name is the event name and cannot use Resend's reserved prefix.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// Schema maps payload keys to string, number, boolean, or date.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub schema: Option<std::collections::BTreeMap<String, String>>,
}
impl CreateEventInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.name.trim().is_empty() || self.name.starts_with("resend:") {
            return None;
        }
        let mut fields = json!({"name":self.name});
        if let Some(schema) = &self.schema {
            if !crate::resource_updates::valid_event_schema(schema) {
                return None;
            }
            fields["schema"] = json!(schema);
        }
        Some(creation_request("/events", fields))
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let mut has_identified_match = false;
        scan_collection(
            client,
            call,
            "/events",
            |fields| {
                let event = crate::event_queries::decode_event(fields)?;
                let has_schema = fields
                    .optional::<serde::de::IgnoredAny>("schema")
                    .ok()?
                    .is_some();
                let matches = self.name == event.name
                    && self.schema.as_ref() == has_schema.then_some(&event.schema);
                Some((event.id, matches))
            },
            |candidate| &candidate.0,
            |candidate| {
                if !candidate.1 {
                    return false;
                }
                if has_identified_match {
                    return true;
                }
                has_identified_match = !candidate.0.is_empty();
                false
            },
        )
    }
}

/// The createEvent mutation bound to a Resend client.
pub struct CreateEventOperation(pub(crate) Arc<Client>);
impl Mutation for CreateEventOperation {
    type Input = CreateEventInput;
    type Output = EventReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateEvent::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createEvent",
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
            |fields| acknowledged_id(fields).map(|id| EventReference { id }),
        )
    }
}
/// Bind createEvent to a named Resend connection and its branch targets.
pub fn new_create_event_step<I>(
    config: MutationStepConfig<I, CreateEventOperation>,
) -> Result<MutationStep<I, CreateEventOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createBroadcast.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateBroadcastInput {
    /// Name is the draft name used to confirm an uncertain create.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// SegmentID is the target segment ID.
    #[serde(deserialize_with = "null_as_default")]
    pub segment_id: String,
    /// From is a verified sender address.
    #[serde(deserialize_with = "null_as_default")]
    pub from: String,
    /// Subject is the email subject.
    #[serde(deserialize_with = "null_as_default")]
    pub subject: String,
    /// ReplyTo contains optional reply addresses.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "Vec::is_empty"
    )]
    pub reply_to: Vec<String>,
    /// PreviewText is optional message preview text.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub preview_text: String,
    /// HTML is an optional HTML body; at least one body format is required.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub html: String,
    /// Text is an optional plain-text body; at least one body format is required.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub text: String,
    /// TopicID optionally scopes the broadcast to a topic.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub topic_id: String,
}
impl CreateBroadcastInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if [&self.name, &self.segment_id, &self.from, &self.subject]
            .iter()
            .any(|v| v.trim().is_empty())
            || self.html.is_empty() && self.text.is_empty()
        {
            return None;
        }
        let mut fields = json!({"name":self.name,"segment_id":self.segment_id,"from":self.from,"subject":self.subject,"send":false});
        for (key, text) in [
            ("html", &self.html),
            ("text", &self.text),
            ("topic_id", &self.topic_id),
            ("preview_text", &self.preview_text),
        ] {
            if !text.is_empty() {
                fields[key] = json!(text);
            }
        }
        if !self.reply_to.is_empty() {
            fields["reply_to"] = json!(self.reply_to);
        }
        Some(creation_request("/broadcasts", fields))
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        scan_collection_details(
            client,
            call,
            "/broadcasts",
            crate::queries::decode_broadcast,
            |row| &row.id,
            |row| {
                if row.name != self.name {
                    return Ok(false);
                }
                client.lookup_detail(
                    call,
                    "/broadcasts",
                    &row.id,
                    crate::resource_creation_details::broadcast_detail,
                )?;
                Ok(true)
            },
        )
    }
}

/// The createBroadcast mutation bound to a Resend client.
pub struct CreateBroadcastOperation(pub(crate) Arc<Client>);
impl Mutation for CreateBroadcastOperation {
    type Input = CreateBroadcastInput;
    type Output = BroadcastReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateBroadcast::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createBroadcast",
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
            |fields| acknowledged_id(fields).map(|id| BroadcastReference { id }),
        )
    }
}
/// Bind createBroadcast to a named Resend connection and its branch targets.
pub fn new_create_broadcast_step<I>(
    config: MutationStepConfig<I, CreateBroadcastOperation>,
) -> Result<MutationStep<I, CreateBroadcastOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createTemplate.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTemplateInput {
    /// Name is the template name used to confirm an uncertain create.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// Alias is an optional stable lookup name.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub alias: String,
    /// From is an optional verified sender.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub from: String,
    /// Subject is an optional subject.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub subject: String,
    /// ReplyTo contains optional reply addresses.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "Vec::is_empty"
    )]
    pub reply_to: Vec<String>,
    /// HTML is the required HTML body.
    #[serde(deserialize_with = "null_as_default")]
    pub html: String,
    /// Text is the optional plain-text body.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub text: String,
    /// Variables declares optional placeholders.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "Vec::is_empty"
    )]
    pub variables: Vec<TemplateVariable>,
}
impl CreateTemplateInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.name.trim().is_empty() || self.html.trim().is_empty() {
            return None;
        }
        let body =
            crate::provider_fields::resource_patch_body(self, Some(("replyTo", "reply_to")))?;
        Some(("/templates".into(), Some(body)))
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let mut has_identified_match = false;
        scan_collection_details(
            client,
            call,
            "/templates",
            crate::templates::decode_template,
            |row| &row.id,
            |row| {
                if row.name != self.name || !self.alias.is_empty() && row.alias != self.alias {
                    return Ok(false);
                }
                if !client.lookup_detail(call, "/templates", &row.id, |detail| {
                    crate::resource_creation_details::matches_template(detail, self)
                })? {
                    return Ok(false);
                }
                if has_identified_match {
                    return Ok(true);
                }
                has_identified_match = !row.id.is_empty();
                Ok(false)
            },
        )
    }
}

/// The createTemplate mutation bound to a Resend client.
pub struct CreateTemplateOperation(pub(crate) Arc<Client>);
impl Mutation for CreateTemplateOperation {
    type Input = CreateTemplateInput;
    type Output = TemplateReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateTemplate::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createTemplate",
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
            |fields| acknowledged_id(fields).map(|id| TemplateReference { id }),
        )
    }
}
/// Bind createTemplate to a named Resend connection and its branch targets.
pub fn new_create_template_step<I>(
    config: MutationStepConfig<I, CreateTemplateOperation>,
) -> Result<MutationStep<I, CreateTemplateOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Input for createAutomation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateAutomationInput {
    /// Name is the automation name.
    #[serde(deserialize_with = "null_as_default")]
    pub name: String,
    /// Status is enabled or disabled; blank uses the provider's disabled default.
    #[serde(
        deserialize_with = "null_as_default",
        skip_serializing_if = "String::is_empty"
    )]
    pub status: String,
    /// Steps contains 1 through 150 nodes including a trigger.
    #[serde(deserialize_with = "null_as_default")]
    pub steps: Vec<AutomationStep>,
    /// Connections links the graph nodes and may be empty.
    pub connections: Option<Vec<AutomationConnection>>,
}
impl CreateAutomationInput {
    fn request(&self) -> Option<(String, Option<Vec<u8>>)> {
        if self.name.trim().is_empty()
            || !matches!(self.status.as_str(), "" | "disabled" | "enabled")
            || !crate::automations::valid_graph(&self.steps, self.connections.as_ref()?)
        {
            return None;
        }
        Some(("/automations".into(), Some(serde_json::to_vec(self).ok()?)))
    }

    fn read_back(&self, client: &Client, call: &Call<'_>) -> Result<(), ()> {
        let mut has_identified_match = false;
        let status = if self.status.is_empty() {
            "disabled"
        } else {
            &self.status
        };
        scan_collection_details(
            client,
            call,
            "/automations",
            crate::automations::decode_automation,
            |row| &row.id,
            |row| {
                if row.name != self.name || row.status != status {
                    return Ok(false);
                }
                if !client.lookup_detail(call, "/automations", &row.id, |detail| {
                    crate::resource_creation_details::matches_automation(detail, self)
                })? {
                    return Ok(false);
                }
                if has_identified_match {
                    return Ok(true);
                }
                has_identified_match = !row.id.is_empty();
                Ok(false)
            },
        )
    }
}

/// The createAutomation mutation bound to a Resend client.
pub struct CreateAutomationOperation(pub(crate) Arc<Client>);
impl Mutation for CreateAutomationOperation {
    type Input = CreateAutomationInput;
    type Output = AutomationReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateAutomation::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(request) = input.request() else {
            return crate::mutation_failure(
                "createAutomation",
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
            |fields| acknowledged_id(fields).map(|id| AutomationReference { id }),
        )
    }
}
/// Bind createAutomation to a named Resend connection and its branch targets.
pub fn new_create_automation_step<I>(
    config: MutationStepConfig<I, CreateAutomationOperation>,
) -> Result<MutationStep<I, CreateAutomationOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
