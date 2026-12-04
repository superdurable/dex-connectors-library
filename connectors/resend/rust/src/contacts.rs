// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend contacts query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use crate::{ContactPage, SegmentPage};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects a contact import.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetContactImportInput {
    /// The import ID.
    pub id: String,
}
/// Reports import row results.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactImportCounts {
    /// The number of rows.
    pub total: i64,
    /// The number of new contacts.
    pub created: i64,
    /// The number of changed contacts.
    pub updated: i64,
    /// The number of ignored rows.
    pub skipped: i64,
    /// The number of failed rows.
    pub failed: i64,
}
/// Describes a queued or completed contact import.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactImport {
    /// The import ID.
    pub id: String,
    /// Queued, in_progress, completed, or failed.
    pub status: String,
    /// The creation timestamp.
    pub created_at: String,
    /// The optional completion timestamp.
    pub completed_at: String,
    /// Reports imported row outcomes.
    pub counts: ContactImportCounts,
}
/// Filters a contact-import page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListContactImportsInput {
    /// Queued, in_progress, completed, or failed; blank includes all.
    pub status: String,
    /// The page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive import ID cursor.
    pub after: String,
}
/// Contains one import page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactImportPage {
    /// Contact import summaries.
    pub data: Vec<ContactImport>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects a contact's segment page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListContactSegmentsInput {
    /// The contact ID or email address.
    #[serde(rename = "contactId")]
    pub contact_id: String,
    /// The page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive segment ID cursor.
    pub after: String,
}
/// Selects contacts belonging to a segment.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListSegmentContactsInput {
    /// The segment ID.
    #[serde(rename = "segmentId")]
    pub segment_id: String,
    /// The page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive contact ID cursor.
    pub after: String,
}
/// Selects a contact's topic subscriptions.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetContactTopicsInput {
    /// The contact ID or email address.
    #[serde(rename = "contactId")]
    pub contact_id: String,
    /// The page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive topic ID cursor.
    pub after: String,
}
/// Contains a topic's name and a contact's subscription choice.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactTopic {
    /// The topic ID.
    pub id: String,
    /// The topic name.
    pub name: String,
    /// Optional topic text.
    pub description: String,
    /// Opt_in or opt_out.
    pub subscription: String,
}
/// Contains one page of a contact's topic subscriptions.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ContactTopicPage {
    /// Topic subscription entries.
    pub data: Vec<ContactTopic>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects a suppression by ID or email.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetSuppressionInput {
    /// The ID or email address.
    pub suppression: String,
}
/// Contains suppression metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct Suppression {
    /// The provider suppression ID.
    pub id: String,
    /// The suppressed address.
    pub email: String,
    /// Bounce, complaint, or manual.
    pub origin: String,
    /// The event or email that caused suppression, when present.
    pub source_id: String,
    /// The creation timestamp.
    pub created_at: String,
}
/// Selects one page, optionally filtered by origin.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListSuppressionsInput {
    /// Bounce, complaint, or manual; blank includes all.
    pub origin: String,
    /// The page size from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive suppression cursor.
    pub after: String,
}
/// Contains one page of suppressions.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct SuppressionPage {
    /// Suppression metadata.
    pub data: Vec<Suppression>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
fn decode_contact_import_counts(fields: &ProviderFields) -> Option<ContactImportCounts> {
    Some(ContactImportCounts {
        total: fields.integer("total")?,
        created: fields.integer("created")?,
        updated: fields.integer("updated")?,
        skipped: fields.integer("skipped")?,
        failed: fields.integer("failed")?,
    })
}
fn decode_contact_import(fields: &ProviderFields) -> Option<ContactImport> {
    Some(ContactImport {
        id: fields.value_or_default("id")?,
        status: fields.value_or_default("status")?,
        created_at: fields.value_or_default("created_at")?,
        completed_at: fields.value_or_default("completed_at")?,
        counts: decode_contact_import_counts(&fields.value_or_default("counts")?)?,
    })
}
fn decode_contact_import_page(fields: &ProviderFields) -> Option<ContactImportPage> {
    Some(ContactImportPage {
        data: fields.records("data", true, decode_contact_import)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
fn decode_contact_topic(fields: &ProviderFields) -> Option<ContactTopic> {
    Some(ContactTopic {
        id: fields.value_or_default("id")?,
        name: fields.value_or_default("name")?,
        description: fields.value_or_default("description")?,
        subscription: fields.value_or_default("subscription")?,
    })
}
fn decode_contact_topic_page(fields: &ProviderFields) -> Option<ContactTopicPage> {
    Some(ContactTopicPage {
        data: fields.records("data", true, decode_contact_topic)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
pub(super) fn decode_suppression(fields: &ProviderFields) -> Option<Suppression> {
    Some(Suppression {
        id: fields.value_or_default("id")?,
        email: fields.value_or_default("email")?,
        origin: fields.value_or_default("origin")?,
        source_id: fields.value_or_default("source_id")?,
        created_at: fields.value_or_default("created_at")?,
    })
}
fn decode_suppression_page(fields: &ProviderFields) -> Option<SuppressionPage> {
    Some(SuppressionPage {
        data: fields.records("data", true, decode_suppression)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Bound getContactImport query.
pub struct GetContactImportOperation(pub(crate) Arc<Client>);
impl Query for GetContactImportOperation {
    type Input = GetContactImportInput;
    type Output = ContactImport;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetContactImport::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getContactImport",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/contacts/imports/{id}"),
            "found",
            |fields| {
                let value = decode_contact_import(fields)?;
                (!value.id.is_empty() && !value.status.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getContactImport to its Resend connection and branch targets.
pub fn new_get_contact_import_step<I>(
    config: QueryStepConfig<I, GetContactImportOperation>,
) -> Result<QueryStep<I, GetContactImportOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listContactImports query.
pub struct ListContactImportsOperation(pub(crate) Arc<Client>);
impl Query for ListContactImportsOperation {
    type Input = ListContactImportsInput;
    type Output = ContactImportPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContactImports::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !input.status.is_empty()
            && !matches!(
                input.status.as_str(),
                "queued" | "in_progress" | "completed" | "failed"
            )
        {
            return failed(
                "listContactImports",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(mut query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listContactImports",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        if !input.status.is_empty() {
            query.push(if query.is_empty() { '?' } else { '&' });
            query.push_str("status=");
            query.push_str(&crate::queries::escape_component(&input.status, true));
        }
        self.0.read(
            call,
            &self.definition(),
            &format!("/contacts/imports{query}"),
            "listed",
            decode_contact_import_page,
        )
    }
}
/// Bind listContactImports to its Resend connection and branch targets.
pub fn new_list_contact_imports_step<I>(
    config: QueryStepConfig<I, ListContactImportsOperation>,
) -> Result<QueryStep<I, ListContactImportsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listContactSegments query.
pub struct ListContactSegmentsOperation(pub(crate) Arc<Client>);
impl Query for ListContactSegmentsOperation {
    type Input = ListContactSegmentsInput;
    type Output = SegmentPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListContactSegments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.contact_id.trim().is_empty() {
            return failed(
                "listContactSegments",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listContactSegments",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let contact_id = crate::queries::escape_component(&input.contact_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/contacts/{contact_id}/segments{query}"),
            "listed",
            |fields| {
                let (data, has_more) =
                    crate::queries::decode_page(fields, crate::queries::decode_segment)?;
                Some(SegmentPage { data, has_more })
            },
        )
    }
}
/// Bind listContactSegments to its Resend connection and branch targets.
pub fn new_list_contact_segments_step<I>(
    config: QueryStepConfig<I, ListContactSegmentsOperation>,
) -> Result<QueryStep<I, ListContactSegmentsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listSegmentContacts query.
pub struct ListSegmentContactsOperation(pub(crate) Arc<Client>);
impl Query for ListSegmentContactsOperation {
    type Input = ListSegmentContactsInput;
    type Output = ContactPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListSegmentContacts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.segment_id.trim().is_empty() {
            return failed(
                "listSegmentContacts",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listSegmentContacts",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let segment_id = crate::queries::escape_component(&input.segment_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/segments/{segment_id}/contacts{query}"),
            "listed",
            |fields| {
                let (data, has_more) =
                    crate::queries::decode_page(fields, crate::queries::decode_contact)?;
                Some(ContactPage { data, has_more })
            },
        )
    }
}
/// Bind listSegmentContacts to its Resend connection and branch targets.
pub fn new_list_segment_contacts_step<I>(
    config: QueryStepConfig<I, ListSegmentContactsOperation>,
) -> Result<QueryStep<I, ListSegmentContactsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getContactTopics query.
pub struct GetContactTopicsOperation(pub(crate) Arc<Client>);
impl Query for GetContactTopicsOperation {
    type Input = GetContactTopicsInput;
    type Output = ContactTopicPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetContactTopics::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.contact_id.trim().is_empty() {
            return failed(
                "getContactTopics",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "getContactTopics",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let contact_id = crate::queries::escape_component(&input.contact_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/contacts/{contact_id}/topics{query}"),
            "found",
            decode_contact_topic_page,
        )
    }
}
/// Bind getContactTopics to its Resend connection and branch targets.
pub fn new_get_contact_topics_step<I>(
    config: QueryStepConfig<I, GetContactTopicsOperation>,
) -> Result<QueryStep<I, GetContactTopicsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getSuppression query.
pub struct GetSuppressionOperation(pub(crate) Arc<Client>);
impl Query for GetSuppressionOperation {
    type Input = GetSuppressionInput;
    type Output = Suppression;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetSuppression::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.suppression.trim().is_empty() {
            return failed(
                "getSuppression",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let suppression = crate::queries::escape_component(&input.suppression, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/suppressions/{suppression}"),
            "found",
            |fields| {
                let value = decode_suppression(fields)?;
                (!value.id.is_empty() && !value.email.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getSuppression to its Resend connection and branch targets.
pub fn new_get_suppression_step<I>(
    config: QueryStepConfig<I, GetSuppressionOperation>,
) -> Result<QueryStep<I, GetSuppressionOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listSuppressions query.
pub struct ListSuppressionsOperation(pub(crate) Arc<Client>);
impl Query for ListSuppressionsOperation {
    type Input = ListSuppressionsInput;
    type Output = SuppressionPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListSuppressions::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !input.origin.is_empty()
            && !matches!(input.origin.as_str(), "bounce" | "complaint" | "manual")
        {
            return failed(
                "listSuppressions",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(mut query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listSuppressions",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        if !input.origin.is_empty() {
            query.push(if query.is_empty() { '?' } else { '&' });
            query.push_str("origin=");
            query.push_str(&crate::queries::escape_component(&input.origin, true));
        }
        self.0.read(
            call,
            &self.definition(),
            &format!("/suppressions{query}"),
            "listed",
            decode_suppression_page,
        )
    }
}
/// Bind listSuppressions to its Resend connection and branch targets.
pub fn new_list_suppressions_step<I>(
    config: QueryStepConfig<I, ListSuppressionsOperation>,
) -> Result<QueryStep<I, ListSuppressionsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
