// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions, provider_fields::ProviderFields,
    resource_actions::acknowledged_id,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

/// One HTML message sent from a verified address.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct SendEmailInput {
    /// Verified sender address.
    pub from: String,
    /// Recipients in delivery order.
    #[serde(deserialize_with = "messages_or_empty")]
    pub to: Vec<String>,
    /// Message subject.
    pub subject: String,
    /// HTML message body.
    pub html: String,
}
impl SendEmailInput {
    fn valid(&self, batch: bool) -> bool {
        let present = |value: &str| {
            if batch {
                !value.trim().is_empty()
            } else {
                !value.is_empty()
            }
        };
        present(&self.from)
            && present(&self.subject)
            && present(&self.html)
            && !self.to.is_empty()
            && (!batch || self.to.len() <= 50)
            && self.to.iter().all(|address| present(address))
    }
}
/// Up to 100 messages delivered with a single provider key.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct SendBatchEmailsInput {
    /// Messages in submission order.
    #[serde(deserialize_with = "messages_or_empty")]
    pub emails: Vec<SendEmailInput>,
}
/// Provider acknowledgement for one email.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct SentEmail {
    /// Stable provider identifier.
    pub id: String,
}
impl SentEmail {
    fn decode(row: &ProviderFields) -> Option<Self> {
        Some(Self {
            id: acknowledged_id(row)?,
        })
    }
}
/// Provider acknowledgements ordered like the submitted messages.
#[derive(Clone, Default, Deserialize, Serialize)]
pub struct SentEmailPage {
    /// One identifier per message. Empty for an unsuccessful send.
    pub data: Vec<SentEmail>,
}

/// The sendEmail mutation bound to a Resend client.
pub struct SendEmailOperation(pub(crate) Arc<Client>);
impl Mutation for SendEmailOperation {
    type Input = SendEmailInput;
    type Output = SentEmail;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendEmail::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let key = call.idempotency_key.as_str();
        if !(input.valid(false)) || key.is_empty() || key.len() > 256 {
            return crate::mutation_failure(
                "sendEmail",
                "defect",
                FailureKind::Validation,
                "invalid email input or idempotency key",
            );
        }
        let body = serde_json::to_vec(input).expect("email fields serialize");
        let response = self
            .0
            .resource_response(call, "POST", "/emails", Some(body), Some(key));
        self.0
            .finish_mutation("sendEmail", response, "sent", false, SentEmail::decode)
    }
}
/// Bind sendEmail to a named Resend connection and its branch targets.
pub fn new_send_email_step<I>(
    config: MutationStepConfig<I, SendEmailOperation>,
) -> Result<MutationStep<I, SendEmailOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

/// The sendBatchEmails mutation bound to a Resend client.
pub struct SendBatchEmailsOperation(pub(crate) Arc<Client>);
impl Mutation for SendBatchEmailsOperation {
    type Input = SendBatchEmailsInput;
    type Output = SentEmailPage;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendBatchEmails::definition()
    }
    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let key = call.idempotency_key.as_str();
        if !((1..=100).contains(&input.emails.len())
            && input.emails.iter().all(|email| email.valid(true)))
            || key.is_empty()
            || key.len() > 256
        {
            return crate::mutation_failure(
                "sendBatchEmails",
                "defect",
                FailureKind::Validation,
                "invalid email input or idempotency key",
            );
        }
        let body = serde_json::to_vec(&input.emails).expect("email fields serialize");
        let response =
            self.0
                .resource_response(call, "POST", "/emails/batch", Some(body), Some(key));
        self.0
            .finish_mutation("sendBatchEmails", response, "sent", false, |fields| {
                let data = fields.records("data", true, SentEmail::decode)?;
                (data.len() == input.emails.len()).then_some(SentEmailPage { data })
            })
    }
}
/// Bind sendBatchEmails to a named Resend connection and its branch targets.
pub fn new_send_batch_emails_step<I>(
    config: MutationStepConfig<I, SendBatchEmailsOperation>,
) -> Result<MutationStep<I, SendBatchEmailsOperation>, ValidationError> {
    if config.connection.provider != "resend" {
        return Err(ValidationError::new(
            "Resend connection provider is invalid",
        ));
    }
    MutationStep::new(config)
}

fn messages_or_empty<'de, T: Deserialize<'de>, D: serde::Deserializer<'de>>(
    decoder: D,
) -> Result<Vec<T>, D::Error> {
    Ok(Option::<Vec<T>>::deserialize(decoder)?.unwrap_or_default())
}
