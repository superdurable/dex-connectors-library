// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Resend email query inputs, results, and Step factories.

use crate::{Client, failed, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
/// Selects a received email.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetReceivedEmailInput {
    /// The received email ID.
    pub id: String,
}
/// Contains metadata but omits Resend's signed download URL.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EmailAttachment {
    /// The attachment ID.
    pub id: String,
    /// The optional original filename.
    pub filename: String,
    /// The MIME content type.
    pub content_type: String,
    /// Identifies an inline attachment.
    pub content_id: String,
    /// Inline or attachment.
    pub content_disposition: String,
    /// The attachment size in bytes.
    pub size: i64,
}
/// Contains safe metadata for a received email.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ReceivedEmail {
    /// The received email ID.
    pub id: String,
    /// The sender address.
    pub from: String,
    /// Recipient addresses.
    pub to: Vec<String>,
    /// The email subject.
    pub subject: String,
    /// The original email Message-ID header.
    pub message_id: String,
    /// The provider receive timestamp.
    pub created_at: String,
    /// Safe attachment metadata.
    pub attachments: Vec<EmailAttachment>,
}
/// Cursor and limit for listReceivedEmails.
pub type ListReceivedEmailsInput = crate::PageInput;
/// Contains one received-email page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ReceivedEmailPage {
    /// Received-email metadata.
    pub data: Vec<ReceivedEmail>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects a sent-email attachment.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetEmailAttachmentInput {
    /// The sent email ID.
    #[serde(rename = "emailId")]
    pub email_id: String,
    /// The attachment ID.
    #[serde(rename = "attachmentId")]
    pub attachment_id: String,
}
/// Selects a page of sent-email attachments.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListEmailAttachmentsInput {
    /// The sent email ID.
    #[serde(rename = "emailId")]
    pub email_id: String,
    /// The page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive attachment ID cursor.
    pub after: String,
}
/// Contains attachment metadata and a continuation flag.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct EmailAttachmentPage {
    /// Attachment metadata without signed download URLs.
    pub data: Vec<EmailAttachment>,
    /// Reports whether another page exists.
    pub has_more: bool,
}
/// Selects a received-email attachment.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct GetReceivedEmailAttachmentInput {
    /// The received email ID.
    #[serde(rename = "emailId")]
    pub email_id: String,
    /// The attachment ID.
    #[serde(rename = "attachmentId")]
    pub attachment_id: String,
}
/// Selects a page of received-email attachments.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct ListReceivedEmailAttachmentsInput {
    /// The received email ID.
    #[serde(rename = "emailId")]
    pub email_id: String,
    /// The page size, from 1 through 100; zero uses Resend's default.
    pub limit: i64,
    /// The exclusive attachment ID cursor.
    pub after: String,
}
fn decode_email_attachment(fields: &ProviderFields) -> Option<EmailAttachment> {
    Some(EmailAttachment {
        id: fields.value_or_default("id")?,
        filename: fields.value_or_default("filename")?,
        content_type: fields.value_or_default("content_type")?,
        content_id: fields.value_or_default("content_id")?,
        content_disposition: fields.value_or_default("content_disposition")?,
        size: fields.integer("size")?,
    })
}
fn decode_received_email(fields: &ProviderFields) -> Option<ReceivedEmail> {
    Some(ReceivedEmail {
        id: fields.value_or_default("id")?,
        from: fields.value_or_default("from")?,
        to: fields
            .optional::<Vec<Option<String>>>("to")
            .ok()?
            .unwrap_or_default()
            .into_iter()
            .map(Option::unwrap_or_default)
            .collect(),
        subject: fields.value_or_default("subject")?,
        message_id: fields.value_or_default("message_id")?,
        created_at: fields.value_or_default("created_at")?,
        attachments: fields.records("attachments", false, decode_email_attachment)?,
    })
}
fn decode_received_email_page(fields: &ProviderFields) -> Option<ReceivedEmailPage> {
    Some(ReceivedEmailPage {
        data: fields.records("data", true, decode_received_email)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
fn decode_email_attachment_page(fields: &ProviderFields) -> Option<EmailAttachmentPage> {
    Some(EmailAttachmentPage {
        data: fields.records("data", true, decode_email_attachment)?,
        has_more: fields.value_or_default("has_more")?,
    })
}
/// Bound getReceivedEmail query.
pub struct GetReceivedEmailOperation(pub(crate) Arc<Client>);
impl Query for GetReceivedEmailOperation {
    type Input = GetReceivedEmailInput;
    type Output = ReceivedEmail;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetReceivedEmail::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.id.trim().is_empty() {
            return failed(
                "getReceivedEmail",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let id = crate::queries::escape_component(&input.id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/emails/receiving/{id}"),
            "found",
            |fields| {
                let value = decode_received_email(fields)?;
                (!value.id.is_empty() && !value.from.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getReceivedEmail to its Resend connection and branch targets.
pub fn new_get_received_email_step<I>(
    config: QueryStepConfig<I, GetReceivedEmailOperation>,
) -> Result<QueryStep<I, GetReceivedEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listReceivedEmails query.
pub struct ListReceivedEmailsOperation(pub(crate) Arc<Client>);
impl Query for ListReceivedEmailsOperation {
    type Input = ListReceivedEmailsInput;
    type Output = ReceivedEmailPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListReceivedEmails::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listReceivedEmails",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        self.0.read(
            call,
            &self.definition(),
            &format!("/emails/receiving{query}"),
            "listed",
            decode_received_email_page,
        )
    }
}
/// Bind listReceivedEmails to its Resend connection and branch targets.
pub fn new_list_received_emails_step<I>(
    config: QueryStepConfig<I, ListReceivedEmailsOperation>,
) -> Result<QueryStep<I, ListReceivedEmailsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getEmailAttachment query.
pub struct GetEmailAttachmentOperation(pub(crate) Arc<Client>);
impl Query for GetEmailAttachmentOperation {
    type Input = GetEmailAttachmentInput;
    type Output = EmailAttachment;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetEmailAttachment::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.email_id.trim().is_empty() || input.attachment_id.trim().is_empty() {
            return failed(
                "getEmailAttachment",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let email_id = crate::queries::escape_component(&input.email_id, false);
        let attachment_id = crate::queries::escape_component(&input.attachment_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/emails/{email_id}/attachments/{attachment_id}"),
            "found",
            |fields| {
                let value = decode_email_attachment(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getEmailAttachment to its Resend connection and branch targets.
pub fn new_get_email_attachment_step<I>(
    config: QueryStepConfig<I, GetEmailAttachmentOperation>,
) -> Result<QueryStep<I, GetEmailAttachmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listEmailAttachments query.
pub struct ListEmailAttachmentsOperation(pub(crate) Arc<Client>);
impl Query for ListEmailAttachmentsOperation {
    type Input = ListEmailAttachmentsInput;
    type Output = EmailAttachmentPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListEmailAttachments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.email_id.trim().is_empty() {
            return failed(
                "listEmailAttachments",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listEmailAttachments",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let email_id = crate::queries::escape_component(&input.email_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/emails/{email_id}/attachments{query}"),
            "listed",
            decode_email_attachment_page,
        )
    }
}
/// Bind listEmailAttachments to its Resend connection and branch targets.
pub fn new_list_email_attachments_step<I>(
    config: QueryStepConfig<I, ListEmailAttachmentsOperation>,
) -> Result<QueryStep<I, ListEmailAttachmentsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound getReceivedEmailAttachment query.
pub struct GetReceivedEmailAttachmentOperation(pub(crate) Arc<Client>);
impl Query for GetReceivedEmailAttachmentOperation {
    type Input = GetReceivedEmailAttachmentInput;
    type Output = EmailAttachment;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetReceivedEmailAttachment::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.email_id.trim().is_empty() || input.attachment_id.trim().is_empty() {
            return failed(
                "getReceivedEmailAttachment",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let email_id = crate::queries::escape_component(&input.email_id, false);
        let attachment_id = crate::queries::escape_component(&input.attachment_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/emails/receiving/{email_id}/attachments/{attachment_id}"),
            "found",
            |fields| {
                let value = decode_email_attachment(fields)?;
                (!value.id.is_empty()).then_some(value)
            },
        )
    }
}
/// Bind getReceivedEmailAttachment to its Resend connection and branch targets.
pub fn new_get_received_email_attachment_step<I>(
    config: QueryStepConfig<I, GetReceivedEmailAttachmentOperation>,
) -> Result<QueryStep<I, GetReceivedEmailAttachmentOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
/// Bound listReceivedEmailAttachments query.
pub struct ListReceivedEmailAttachmentsOperation(pub(crate) Arc<Client>);
impl Query for ListReceivedEmailAttachmentsOperation {
    type Input = ListReceivedEmailAttachmentsInput;
    type Output = EmailAttachmentPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListReceivedEmailAttachments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if input.email_id.trim().is_empty() {
            return failed(
                "listReceivedEmailAttachments",
                "defect",
                FailureKind::Validation,
                "invalid Resend resource selection",
            );
        }
        let Some(query) = crate::queries::resource_page_query(input.limit, &input.after, false)
        else {
            return failed(
                "listReceivedEmailAttachments",
                "defect",
                FailureKind::Validation,
                "invalid pagination",
            );
        };
        let email_id = crate::queries::escape_component(&input.email_id, false);
        self.0.read(
            call,
            &self.definition(),
            &format!("/emails/receiving/{email_id}/attachments{query}"),
            "listed",
            decode_email_attachment_page,
        )
    }
}
/// Bind listReceivedEmailAttachments to its Resend connection and branch targets.
pub fn new_list_received_email_attachments_step<I>(
    config: QueryStepConfig<I, ListReceivedEmailAttachmentsOperation>,
) -> Result<QueryStep<I, ListReceivedEmailAttachmentsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    QueryStep::new(config)
}
