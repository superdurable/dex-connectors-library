// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, DomainClaim, generated_definitions, provider_fields::ProviderFields,
    resource_query_parameters::segment,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

pub(super) fn acknowledged_id(fields: &ProviderFields) -> Option<String> {
    let id: String = fields.value_or_default("id")?;
    (!id.is_empty()).then_some(id)
}
/// Select the Resend resource for stopAutomation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct StopAutomationInput {
    /// Resend resource identifier.
    pub id: String,
}
/// Provider acknowledgement for stopAutomation.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct AutomationStatus {
    /// Resend resource identifier.
    pub id: String,
    /// Resulting automation state, which must be disabled.
    pub status: String,
}

/// The stopAutomation mutation bound to a Resend client.
pub struct StopAutomationOperation(pub(crate) Arc<Client>);
impl Mutation for StopAutomationOperation {
    type Input = StopAutomationInput;
    type Output = AutomationStatus;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::StopAutomation::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(identifier) = segment(&input.id) else {
            return crate::mutation_failure(
                "stopAutomation",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.mutate_resource(
            call,
            "stopAutomation",
            &format!("/automations/{}/stop", identifier),
            "POST",
            "stopped",
            |fields| {
                let status: String = fields.value_or_default("status")?;
                let id = acknowledged_id(fields)?;
                (status == "disabled").then_some(AutomationStatus { id, status })
            },
        )
    }
}
/// Bind stopAutomation to a named Resend connection and its branch targets.
pub fn new_stop_automation_step<I>(
    config: MutationStepConfig<I, StopAutomationOperation>,
) -> Result<MutationStep<I, StopAutomationOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Select the Resend resource for publishTemplate.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct PublishTemplateInput {
    /// Resend resource identifier.
    pub id: String,
}
/// Provider acknowledgement for publishTemplate.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct TemplateReference {
    /// Resend resource identifier.
    pub id: String,
}

/// The publishTemplate mutation bound to a Resend client.
pub struct PublishTemplateOperation(pub(crate) Arc<Client>);
impl Mutation for PublishTemplateOperation {
    type Input = PublishTemplateInput;
    type Output = TemplateReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::PublishTemplate::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(identifier) = segment(&input.id) else {
            return crate::mutation_failure(
                "publishTemplate",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.mutate_resource(
            call,
            "publishTemplate",
            &format!("/templates/{}/publish", identifier),
            "POST",
            "published",
            |fields| {
                Some(TemplateReference {
                    id: acknowledged_id(fields)?,
                })
            },
        )
    }
}
/// Bind publishTemplate to a named Resend connection and its branch targets.
pub fn new_publish_template_step<I>(
    config: MutationStepConfig<I, PublishTemplateOperation>,
) -> Result<MutationStep<I, PublishTemplateOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Select the Resend resource for cancelBroadcast.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct CancelBroadcastInput {
    /// Resend resource identifier.
    pub id: String,
}
/// Provider acknowledgement for cancelBroadcast.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct BroadcastReference {
    /// Resend resource identifier.
    pub id: String,
}

/// The cancelBroadcast mutation bound to a Resend client.
pub struct CancelBroadcastOperation(pub(crate) Arc<Client>);
impl Mutation for CancelBroadcastOperation {
    type Input = CancelBroadcastInput;
    type Output = BroadcastReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CancelBroadcast::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(identifier) = segment(&input.id) else {
            return crate::mutation_failure(
                "cancelBroadcast",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.mutate_resource(
            call,
            "cancelBroadcast",
            &format!("/broadcasts/{}/cancel", identifier),
            "POST",
            "cancelled",
            |fields| {
                Some(BroadcastReference {
                    id: acknowledged_id(fields)?,
                })
            },
        )
    }
}
/// Bind cancelBroadcast to a named Resend connection and its branch targets.
pub fn new_cancel_broadcast_step<I>(
    config: MutationStepConfig<I, CancelBroadcastOperation>,
) -> Result<MutationStep<I, CancelBroadcastOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Select the Resend resource for verifyDomain.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct VerifyDomainInput {
    /// Resend resource identifier.
    pub id: String,
}
/// Provider acknowledgement for verifyDomain.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct DomainReference {
    /// Resend resource identifier.
    pub id: String,
}

/// The verifyDomain mutation bound to a Resend client.
pub struct VerifyDomainOperation(pub(crate) Arc<Client>);
impl Mutation for VerifyDomainOperation {
    type Input = VerifyDomainInput;
    type Output = DomainReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::VerifyDomain::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(identifier) = segment(&input.id) else {
            return crate::mutation_failure(
                "verifyDomain",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.mutate_resource(
            call,
            "verifyDomain",
            &format!("/domains/{}/verify", identifier),
            "POST",
            "verificationStarted",
            |fields| {
                Some(DomainReference {
                    id: acknowledged_id(fields)?,
                })
            },
        )
    }
}
/// Bind verifyDomain to a named Resend connection and its branch targets.
pub fn new_verify_domain_step<I>(
    config: MutationStepConfig<I, VerifyDomainOperation>,
) -> Result<MutationStep<I, VerifyDomainOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Select the Resend resource for cancelScheduledEmail.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct CancelScheduledEmailInput {
    /// Resend resource identifier.
    pub id: String,
}
/// Provider acknowledgement for cancelScheduledEmail.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EmailReference {
    /// Resend resource identifier.
    pub id: String,
}

/// The cancelScheduledEmail mutation bound to a Resend client.
pub struct CancelScheduledEmailOperation(pub(crate) Arc<Client>);
impl Mutation for CancelScheduledEmailOperation {
    type Input = CancelScheduledEmailInput;
    type Output = EmailReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CancelScheduledEmail::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(identifier) = segment(&input.id) else {
            return crate::mutation_failure(
                "cancelScheduledEmail",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.mutate_resource(
            call,
            "cancelScheduledEmail",
            &format!("/emails/{}/cancel", identifier),
            "POST",
            "cancelled",
            |fields| {
                Some(EmailReference {
                    id: acknowledged_id(fields)?,
                })
            },
        )
    }
}
/// Bind cancelScheduledEmail to a named Resend connection and its branch targets.
pub fn new_cancel_scheduled_email_step<I>(
    config: MutationStepConfig<I, CancelScheduledEmailOperation>,
) -> Result<MutationStep<I, CancelScheduledEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
/// Select the Resend resource for verifyDomainClaim.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct VerifyDomainClaimInput {
    /// Placeholder domain identifier.
    #[serde(rename = "domainId")]
    pub domain_id: String,
}

/// The verifyDomainClaim mutation bound to a Resend client.
pub struct VerifyDomainClaimOperation(pub(crate) Arc<Client>);
impl Mutation for VerifyDomainClaimOperation {
    type Input = VerifyDomainClaimInput;
    type Output = DomainClaim;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::VerifyDomainClaim::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(identifier) = segment(&input.domain_id) else {
            return crate::mutation_failure(
                "verifyDomainClaim",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource identifier",
            );
        };
        self.0.mutate_resource(
            call,
            "verifyDomainClaim",
            &format!("/domains/{}/claim/verify", identifier),
            "POST",
            "verificationStarted",
            |fields| {
                let claim = crate::account_reads::decode_domain_claim(fields)?;
                (!claim.id.is_empty() && !claim.name.is_empty()).then_some(claim)
            },
        )
    }
}
/// Bind verifyDomainClaim to a named Resend connection and its branch targets.
pub fn new_verify_domain_claim_step<I>(
    config: MutationStepConfig<I, VerifyDomainClaimOperation>,
) -> Result<MutationStep<I, VerifyDomainClaimOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// Contact segment membership fields for ContactSegmentInput.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactSegmentInput {
    /// Contact ID or email address.
    #[serde(rename = "contactId")]
    pub contact_id: String,
    /// Resend segment ID.
    #[serde(rename = "segmentId")]
    pub segment_id: String,
}
/// Contact segment membership fields for ContactSegmentReference.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactSegmentReference {
    /// Provider contact ID.
    pub contact_id: String,
    /// Resend segment ID.
    pub segment_id: String,
}
/// Contact segment membership fields for RemovedContactSegment.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct RemovedContactSegment {
    /// Provider contact ID.
    pub contact_id: String,
    /// Resend segment ID.
    pub segment_id: String,
    /// Whether Resend acknowledged removal.
    pub deleted: bool,
}

impl ContactSegmentInput {
    fn path(&self) -> Option<String> {
        Some(format!(
            "/contacts/{}/segments/{}",
            segment(&self.contact_id)?,
            segment(&self.segment_id)?
        ))
    }
}
fn contact_membership(fields: &ProviderFields) -> Option<ContactSegmentReference> {
    let contact_id: String = fields.value_or_default("contact_id")?;
    let segment_id: String = fields.value_or_default("segment_id")?;
    (!contact_id.is_empty() && !segment_id.is_empty()).then_some(ContactSegmentReference {
        contact_id,
        segment_id,
    })
}

/// The addContactToSegment mutation bound to a Resend client.
pub struct AddContactToSegmentOperation(pub(crate) Arc<Client>);
impl Mutation for AddContactToSegmentOperation {
    type Input = ContactSegmentInput;
    type Output = ContactSegmentReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::AddContactToSegment::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.path() else {
            return crate::mutation_failure(
                "addContactToSegment",
                "defect",
                FailureKind::Validation,
                "contact and segment IDs are required",
            );
        };
        self.0.mutate_resource(
            call,
            "addContactToSegment",
            &path,
            "POST",
            "added",
            contact_membership,
        )
    }
}
/// Bind addContactToSegment to a named Resend connection and its branch targets.
pub fn new_add_contact_to_segment_step<I>(
    config: MutationStepConfig<I, AddContactToSegmentOperation>,
) -> Result<MutationStep<I, AddContactToSegmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// The removeContactFromSegment mutation bound to a Resend client.
pub struct RemoveContactFromSegmentOperation(pub(crate) Arc<Client>);
impl Mutation for RemoveContactFromSegmentOperation {
    type Input = ContactSegmentInput;
    type Output = RemovedContactSegment;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::RemoveContactFromSegment::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let Some(path) = input.path() else {
            return crate::mutation_failure(
                "removeContactFromSegment",
                "defect",
                FailureKind::Validation,
                "contact and segment IDs are required",
            );
        };
        self.0.mutate_resource(
            call,
            "removeContactFromSegment",
            &path,
            "DELETE",
            "removed",
            |fields| {
                let membership = contact_membership(fields)?;
                fields
                    .value_or_default::<bool>("deleted")?
                    .then_some(RemovedContactSegment {
                        contact_id: membership.contact_id,
                        segment_id: membership.segment_id,
                        deleted: true,
                    })
            },
        )
    }
}
/// Bind removeContactFromSegment to a named Resend connection and its branch targets.
pub fn new_remove_contact_from_segment_step<I>(
    config: MutationStepConfig<I, RemoveContactFromSegmentOperation>,
) -> Result<MutationStep<I, RemoveContactFromSegmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
