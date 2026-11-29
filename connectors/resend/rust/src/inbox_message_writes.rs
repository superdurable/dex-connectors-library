// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, InboxDraftReference, generated_definitions, resource_actions::acknowledged_id,
    resource_query_parameters::segment,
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

/// Input for replyInboxThreadEmail.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReplyInboxThreadEmailInput {
    /// InboxID is the inbox ID or address.
    #[serde(deserialize_with = "null_as_default")]
    pub inbox_id: String,
    /// ThreadID is the thread ID.
    #[serde(deserialize_with = "null_as_default")]
    pub thread_id: String,
    /// EmailID is the email ID.
    #[serde(deserialize_with = "null_as_default")]
    pub email_id: String,
    /// Html is the HTML body; supply Html or Text.
    #[serde(deserialize_with = "null_as_default")]
    pub html: String,
    /// Text is the plain-text body; supply Html or Text.
    #[serde(deserialize_with = "null_as_default")]
    pub text: String,
    /// Subject overrides the default reply subject.
    #[serde(deserialize_with = "null_as_default")]
    pub subject: String,
    /// ReplyAll copies all eligible original recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub reply_all: bool,
    /// Cc adds CC recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub cc: Vec<String>,
    /// Bcc adds BCC recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub bcc: Vec<String>,
}

/// Input for forwardInboxThreadEmail.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ForwardInboxThreadEmailInput {
    /// InboxID is the inbox ID or address.
    #[serde(deserialize_with = "null_as_default")]
    pub inbox_id: String,
    /// ThreadID is the thread ID.
    #[serde(deserialize_with = "null_as_default")]
    pub thread_id: String,
    /// EmailID is the email ID.
    #[serde(deserialize_with = "null_as_default")]
    pub email_id: String,
    /// To contains at least one recipient address.
    #[serde(deserialize_with = "null_as_default")]
    pub to: Vec<String>,
    /// Cc adds CC recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub cc: Vec<String>,
    /// Bcc adds BCC recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub bcc: Vec<String>,
    /// Html is an optional HTML note above the forwarded message.
    #[serde(deserialize_with = "null_as_default")]
    pub html: String,
    /// Text is an optional plain-text note above the forwarded message.
    #[serde(deserialize_with = "null_as_default")]
    pub text: String,
    /// Subject overrides the default forward subject.
    #[serde(deserialize_with = "null_as_default")]
    pub subject: String,
}

/// Input for createInboxDraft.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateInboxDraftInput {
    /// InboxID is the inbox ID or address.
    #[serde(deserialize_with = "null_as_default")]
    pub inbox_id: String,
    /// To lists recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub to: Vec<String>,
    /// Cc lists CC recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub cc: Vec<String>,
    /// Bcc lists BCC recipients.
    #[serde(deserialize_with = "null_as_default")]
    pub bcc: Vec<String>,
    /// Subject is the optional draft subject.
    #[serde(deserialize_with = "null_as_default")]
    pub subject: String,
    /// Text is the optional plain-text body.
    #[serde(deserialize_with = "null_as_default")]
    pub text: String,
    /// Html is the optional HTML body.
    #[serde(deserialize_with = "null_as_default")]
    pub html: String,
    /// ThreadID identifies the reply thread when paired with ReplyToEmailID.
    #[serde(deserialize_with = "null_as_default")]
    pub thread_id: String,
    /// ReplyToEmailID identifies the replied-to email when paired with ThreadID.
    #[serde(deserialize_with = "null_as_default")]
    pub reply_to_email_id: String,
}

/// Input for sendInboxDraft.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendInboxDraftInput {
    /// InboxID is the inbox ID or address.
    #[serde(deserialize_with = "null_as_default")]
    pub inbox_id: String,
    /// DraftID is the draft ID.
    #[serde(deserialize_with = "null_as_default")]
    pub draft_id: String,
}

/// Provider acknowledgement containing the sent message ID.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SentInboxDraft {
    /// Provider identifier of the sent message.
    #[serde(deserialize_with = "null_as_default")]
    pub id: String,
}

/// Provider acknowledgement containing the sent message ID.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SentInboxThreadEmail {
    /// Provider identifier of the sent message.
    #[serde(deserialize_with = "null_as_default")]
    pub id: String,
}

fn message_fields(
    subject: &str,
    text: &str,
    html: &str,
    cc: &[String],
    bcc: &[String],
) -> Map<String, Value> {
    let mut fields = Map::new();
    for (key, value) in [("subject", subject), ("text", text), ("html", html)] {
        if !value.is_empty() {
            fields.insert(key.to_owned(), json!(value));
        }
    }
    for (key, values) in [("cc", cc), ("bcc", bcc)] {
        if !values.is_empty() {
            fields.insert(key.to_owned(), json!(values));
        }
    }
    fields
}

impl ReplyInboxThreadEmailInput {
    fn path(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/threads/{}/emails/{}/reply",
            segment(&self.inbox_id)?,
            segment(&self.thread_id)?,
            segment(&self.email_id)?
        ))
    }
    fn body(&self) -> Option<Vec<u8>> {
        if self.html.trim().is_empty() && self.text.trim().is_empty() {
            return None;
        }
        let mut fields = message_fields(&self.subject, &self.text, &self.html, &self.cc, &self.bcc);
        if self.reply_all {
            fields.insert("reply_all".into(), json!(true));
        }
        serde_json::to_vec(&fields).ok()
    }
}
/// The replyInboxThreadEmail mutation bound to a Resend client.
pub struct ReplyInboxThreadEmailOperation(pub(crate) Arc<Client>);
impl Mutation for ReplyInboxThreadEmailOperation {
    type Input = ReplyInboxThreadEmailInput;
    type Output = SentInboxThreadEmail;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::ReplyInboxThreadEmail::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let invalid = || {
            crate::mutation_failure(
                "replyInboxThreadEmail",
                "defect",
                FailureKind::Validation,
                "invalid inbox input or provider key",
            )
        };
        let Some(path) = input.path() else {
            return invalid();
        };
        let key = call.idempotency_key.as_str();
        if key.is_empty() || key.len() > 256 {
            return invalid();
        }
        let Some(body) = input.body() else {
            return invalid();
        };
        let response = self
            .0
            .resource_response(call, "POST", &path, Some(body), Some(key));
        self.0
            .finish_mutation("replyInboxThreadEmail", response, "sent", true, |fields| {
                acknowledged_id(fields).map(|id| SentInboxThreadEmail { id })
            })
    }
}
/// Bind replyInboxThreadEmail to a named Resend connection and its branch targets.
pub fn new_reply_inbox_thread_email_step<I>(
    config: MutationStepConfig<I, ReplyInboxThreadEmailOperation>,
) -> Result<MutationStep<I, ReplyInboxThreadEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl ForwardInboxThreadEmailInput {
    fn path(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/threads/{}/emails/{}/forward",
            segment(&self.inbox_id)?,
            segment(&self.thread_id)?,
            segment(&self.email_id)?
        ))
    }
    fn body(&self) -> Option<Vec<u8>> {
        if self.to.is_empty() || self.to.iter().any(|address| address.trim().is_empty()) {
            return None;
        }
        let mut fields = message_fields(&self.subject, &self.text, &self.html, &self.cc, &self.bcc);
        fields.insert("to".into(), json!(self.to));
        serde_json::to_vec(&fields).ok()
    }
}
/// The forwardInboxThreadEmail mutation bound to a Resend client.
pub struct ForwardInboxThreadEmailOperation(pub(crate) Arc<Client>);
impl Mutation for ForwardInboxThreadEmailOperation {
    type Input = ForwardInboxThreadEmailInput;
    type Output = SentInboxThreadEmail;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::ForwardInboxThreadEmail::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let invalid = || {
            crate::mutation_failure(
                "forwardInboxThreadEmail",
                "defect",
                FailureKind::Validation,
                "invalid inbox input or provider key",
            )
        };
        let Some(path) = input.path() else {
            return invalid();
        };
        let key = call.idempotency_key.as_str();
        if key.is_empty() || key.len() > 256 {
            return invalid();
        }
        let Some(body) = input.body() else {
            return invalid();
        };
        let response = self
            .0
            .resource_response(call, "POST", &path, Some(body), Some(key));
        self.0.finish_mutation(
            "forwardInboxThreadEmail",
            response,
            "sent",
            true,
            |fields| acknowledged_id(fields).map(|id| SentInboxThreadEmail { id }),
        )
    }
}
/// Bind forwardInboxThreadEmail to a named Resend connection and its branch targets.
pub fn new_forward_inbox_thread_email_step<I>(
    config: MutationStepConfig<I, ForwardInboxThreadEmailOperation>,
) -> Result<MutationStep<I, ForwardInboxThreadEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl CreateInboxDraftInput {
    fn path(&self) -> Option<String> {
        Some(format!("/inboxes/{}/drafts", segment(&self.inbox_id)?))
    }
    fn body(&self) -> Option<Vec<u8>> {
        let mut recipients = self.to.iter().chain(&self.cc).chain(&self.bcc);
        if self.thread_id.is_empty() != self.reply_to_email_id.is_empty()
            || recipients.clone().count() > 50
            || recipients.any(|address| address.trim().is_empty())
            || (self.to.is_empty()
                && self.cc.is_empty()
                && self.bcc.is_empty()
                && [&self.text, &self.html, &self.subject]
                    .iter()
                    .all(|s| s.trim().is_empty()))
        {
            return None;
        }
        let mut fields = message_fields(&self.subject, &self.text, &self.html, &self.cc, &self.bcc);
        if !self.to.is_empty() {
            fields.insert("to".into(), json!(self.to));
        }
        if !self.thread_id.is_empty() {
            fields.insert("thread_id".into(), json!(self.thread_id));
            fields.insert("reply_to_email_id".into(), json!(self.reply_to_email_id));
        }
        serde_json::to_vec(&fields).ok()
    }
}
/// The createInboxDraft mutation bound to a Resend client.
pub struct CreateInboxDraftOperation(pub(crate) Arc<Client>);
impl Mutation for CreateInboxDraftOperation {
    type Input = CreateInboxDraftInput;
    type Output = InboxDraftReference;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::CreateInboxDraft::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let invalid = || {
            crate::mutation_failure(
                "createInboxDraft",
                "defect",
                FailureKind::Validation,
                "invalid inbox input or provider key",
            )
        };
        let Some(path) = input.path() else {
            return invalid();
        };
        let key = call.idempotency_key.as_str();
        if key.is_empty() || key.len() > 256 {
            return invalid();
        }
        let Some(body) = input.body() else {
            return invalid();
        };
        let response = self
            .0
            .resource_response(call, "POST", &path, Some(body), Some(key));
        self.0
            .finish_mutation("createInboxDraft", response, "created", true, |fields| {
                acknowledged_id(fields).map(|id| InboxDraftReference { id })
            })
    }
}
/// Bind createInboxDraft to a named Resend connection and its branch targets.
pub fn new_create_inbox_draft_step<I>(
    config: MutationStepConfig<I, CreateInboxDraftOperation>,
) -> Result<MutationStep<I, CreateInboxDraftOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

impl SendInboxDraftInput {
    fn path(&self) -> Option<String> {
        Some(format!(
            "/inboxes/{}/drafts/{}/send",
            segment(&self.inbox_id)?,
            segment(&self.draft_id)?
        ))
    }
}
/// The sendInboxDraft mutation bound to a Resend client.
pub struct SendInboxDraftOperation(pub(crate) Arc<Client>);
impl Mutation for SendInboxDraftOperation {
    type Input = SendInboxDraftInput;
    type Output = SentInboxDraft;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendInboxDraft::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let invalid = || {
            crate::mutation_failure(
                "sendInboxDraft",
                "defect",
                FailureKind::Validation,
                "invalid inbox input or provider key",
            )
        };
        let Some(path) = input.path() else {
            return invalid();
        };
        let key = call.idempotency_key.as_str();
        if key.is_empty() || key.len() > 256 {
            return invalid();
        }

        let response = self
            .0
            .resource_response(call, "POST", &path, None, Some(key));
        self.0
            .finish_mutation("sendInboxDraft", response, "sent", true, |fields| {
                acknowledged_id(fields).map(|id| SentInboxDraft { id })
            })
    }
}
/// Bind sendInboxDraft to a named Resend connection and its branch targets.
pub fn new_send_inbox_draft_step<I>(
    config: MutationStepConfig<I, SendInboxDraftOperation>,
) -> Result<MutationStep<I, SendInboxDraftOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}
