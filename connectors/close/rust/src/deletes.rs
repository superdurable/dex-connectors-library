// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions as definitions, models::*, responses};
use dex_connectors_sdk::{
    self as sdk, Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError, providerhttp,
};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// Removes a Close record by ID and returns its ID when the provider confirms deletion.
pub struct RecordDeletion<I, O> {
    client: Arc<Client>,
    definition: fn() -> MutationDefinition,
    collection: &'static str,
    prefix: &'static str,
    validation_message: &'static str,
    identifier: fn(&I) -> &str,
    result: fn(String) -> O,
}
impl<I, O: sdk::dex_sdk::Value + Clone> Mutation for RecordDeletion<I, O> {
    type Input = I;
    type Output = O;
    fn definition(&self) -> MutationDefinition {
        (self.definition)()
    }
    fn idempotency_key(&self, id: &CallId, _: &I) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &I) -> MutationAttempt<O> {
        let operation = self.definition().operation.operation_id;
        let failure = |kind, message: &str| Failure::new(kind, "close", &operation, message);
        let fail = |branch, kind, message: &str| {
            MutationAttempt::branch(
                branch,
                (self.result)(String::new()),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, message: &str, delay| MutationAttempt::retry(failure(kind, message), delay);
        let id = (self.identifier)(input);
        let Some(path) = responses::detail_path(self.collection, id, self.prefix) else {
            return fail("defect", FailureKind::Validation, self.validation_message);
        };
        let repeated = call.attempt().unwrap_or(1) > 1;
        let mut response = match self.client.send(call, "DELETE", &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) if repeated => {
                return retry(
                    FailureKind::Transport,
                    "an earlier write remains unconfirmed",
                    0.0,
                );
            }
            Err(FailureKind::Authentication) => {
                return fail(
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials are unavailable or invalid",
                );
            }
            Err(kind) => return retry(kind, "provider request failed", 0.0),
        };
        let status = response.status();
        if matches!(status, 408 | 409 | 429 | 500..) {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return if status == 429 {
                retry(FailureKind::RateLimit, "provider rate limit", delay)
            } else {
                retry(
                    FailureKind::Availability,
                    "provider temporarily unavailable",
                    delay,
                )
            };
        }
        let deleted = || {
            MutationAttempt::branch(
                "deleted",
                (self.result)(id.to_owned()),
                Receipt::default(),
                None,
            )
        };
        let body = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes);
        if status != 200 {
            if !repeated
                && matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
                && body
                    .ok()
                    .and_then(|bytes| write_fields(&bytes))
                    .is_some_and(|fields| confirms_refusal(&fields))
            {
                if status == 404 {
                    return deleted();
                }
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return fail(
                    "providerRejected",
                    kind,
                    &format!("provider rejected HTTP {status}"),
                );
            }
            return retry(
                FailureKind::Transport,
                "provider write outcome is unknown",
                0.0,
            );
        }
        let bytes = match body {
            Ok(bytes) => bytes,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return retry(
                    FailureKind::ResponseTooLarge,
                    "provider response exceeded configured limit",
                    0.0,
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Transport,
                    "provider response was interrupted",
                    0.0,
                );
            }
        };
        let Some(fields) = write_fields(&bytes) else {
            return retry(
                FailureKind::Protocol,
                "provider returned unusable JSON",
                0.0,
            );
        };
        if has_value(&fields, "error")
            || has_value(&fields, "errors")
            || raw_field(&fields, "success") == Some("false")
        {
            return retry(
                FailureKind::Protocol,
                "provider write response is contradictory",
                0.0,
            );
        }
        deleted()
    }
}
type WriteFields = BTreeMap<String, Box<RawValue>>;
fn write_fields(bytes: &[u8]) -> Option<WriteFields> {
    serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()
}
fn raw_field<'a>(fields: &'a WriteFields, key: &str) -> Option<&'a str> {
    fields.get(key).map(|raw| raw.get())
}
fn has_value(fields: &WriteFields, key: &str) -> bool {
    !matches!(raw_field(fields, key), None | Some("null" | "[]" | "{}"))
}
fn confirms_refusal(fields: &WriteFields) -> bool {
    raw_field(fields, "success") != Some("true")
        && !["data", "result", "results"]
            .iter()
            .any(|key| has_value(fields, key))
        && ["code", "message", "error", "errors", "errorInfo"]
            .iter()
            .any(|key| has_value(fields, key) && raw_field(fields, key) != Some("\"\""))
}

/// Delete the selected Close lead.
pub type DeleteLeadOperation = RecordDeletion<DeleteLeadInput, DeletedLead>;
impl Client {
    /// Delete the selected Close lead.
    pub fn delete_lead(self: &Arc<Self>) -> DeleteLeadOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteLead::definition,
            collection: "/lead/",
            prefix: "lead_",
            validation_message: "leadId must be a Close lead ID",
            identifier: |input| &input.lead_id,
            result: |lead_id| DeletedLead { lead_id },
        }
    }
}
/// Configure the deleteLead Step and its deleted branch.
pub fn new_delete_lead_step<I>(
    config: MutationStepConfig<I, DeleteLeadOperation>,
) -> Result<MutationStep<I, DeleteLeadOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close contact.
pub type DeleteContactOperation = RecordDeletion<DeleteContactInput, DeletedContact>;
impl Client {
    /// Delete the selected Close contact.
    pub fn delete_contact(self: &Arc<Self>) -> DeleteContactOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteContact::definition,
            collection: "/contact/",
            prefix: "cont_",
            validation_message: "contactId must be a Close contact ID",
            identifier: |input| &input.contact_id,
            result: |contact_id| DeletedContact { contact_id },
        }
    }
}
/// Configure the deleteContact Step and its deleted branch.
pub fn new_delete_contact_step<I>(
    config: MutationStepConfig<I, DeleteContactOperation>,
) -> Result<MutationStep<I, DeleteContactOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close opportunity.
pub type DeleteOpportunityOperation = RecordDeletion<DeleteOpportunityInput, DeletedOpportunity>;
impl Client {
    /// Delete the selected Close opportunity.
    pub fn delete_opportunity(self: &Arc<Self>) -> DeleteOpportunityOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteOpportunity::definition,
            collection: "/opportunity/",
            prefix: "oppo_",
            validation_message: "opportunityId is invalid",
            identifier: |input| &input.opportunity_id,
            result: |opportunity_id| DeletedOpportunity { opportunity_id },
        }
    }
}
/// Configure the deleteOpportunity Step and its deleted branch.
pub fn new_delete_opportunity_step<I>(
    config: MutationStepConfig<I, DeleteOpportunityOperation>,
) -> Result<MutationStep<I, DeleteOpportunityOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close task.
pub type DeleteTaskOperation = RecordDeletion<DeleteTaskInput, DeletedTask>;
impl Client {
    /// Delete the selected Close task.
    pub fn delete_task(self: &Arc<Self>) -> DeleteTaskOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteTask::definition,
            collection: "/task/",
            prefix: "task_",
            validation_message: "taskId is invalid",
            identifier: |input| &input.task_id,
            result: |task_id| DeletedTask { task_id },
        }
    }
}
/// Configure the deleteTask Step and its deleted branch.
pub fn new_delete_task_step<I>(
    config: MutationStepConfig<I, DeleteTaskOperation>,
) -> Result<MutationStep<I, DeleteTaskOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close note.
pub type DeleteNoteOperation = RecordDeletion<DeleteNoteInput, DeletedNote>;
impl Client {
    /// Delete the selected Close note.
    pub fn delete_note(self: &Arc<Self>) -> DeleteNoteOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteNote::definition,
            collection: "/activity/note/",
            prefix: "acti_",
            validation_message: "noteId is invalid",
            identifier: |input| &input.note_id,
            result: |note_id| DeletedNote { note_id },
        }
    }
}
/// Configure the deleteNote Step and its deleted branch.
pub fn new_delete_note_step<I>(
    config: MutationStepConfig<I, DeleteNoteOperation>,
) -> Result<MutationStep<I, DeleteNoteOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close call.
pub type DeleteCallOperation = RecordDeletion<DeleteCallInput, DeletedCall>;
impl Client {
    /// Delete the selected Close call.
    pub fn delete_call(self: &Arc<Self>) -> DeleteCallOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteCall::definition,
            collection: "/activity/call/",
            prefix: "acti_",
            validation_message: "callId is invalid",
            identifier: |input| &input.call_id,
            result: |call_id| DeletedCall { call_id },
        }
    }
}
/// Configure the deleteCall Step and its deleted branch.
pub fn new_delete_call_step<I>(
    config: MutationStepConfig<I, DeleteCallOperation>,
) -> Result<MutationStep<I, DeleteCallOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close email.
pub type DeleteEmailOperation = RecordDeletion<DeleteEmailInput, DeletedEmail>;
impl Client {
    /// Delete the selected Close email.
    pub fn delete_email(self: &Arc<Self>) -> DeleteEmailOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteEmail::definition,
            collection: "/activity/email/",
            prefix: "acti_",
            validation_message: "emailId is invalid",
            identifier: |input| &input.email_id,
            result: |email_id| DeletedEmail { email_id },
        }
    }
}
/// Configure the deleteEmail Step and its deleted branch.
pub fn new_delete_email_step<I>(
    config: MutationStepConfig<I, DeleteEmailOperation>,
) -> Result<MutationStep<I, DeleteEmailOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close SMS.
pub type DeleteSMSOperation = RecordDeletion<DeleteSMSInput, DeletedSMS>;
impl Client {
    /// Delete the selected Close SMS.
    pub fn delete_sms(self: &Arc<Self>) -> DeleteSMSOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteSMS::definition,
            collection: "/activity/sms/",
            prefix: "acti_",
            validation_message: "smsId is invalid",
            identifier: |input| &input.sms_id,
            result: |sms_id| DeletedSMS { sms_id },
        }
    }
}
/// Configure the deleteSMS Step and its deleted branch.
pub fn new_delete_sms_step<I>(
    config: MutationStepConfig<I, DeleteSMSOperation>,
) -> Result<MutationStep<I, DeleteSMSOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Delete the selected Close meeting.
pub type DeleteMeetingOperation = RecordDeletion<DeleteMeetingInput, DeletedMeeting>;
impl Client {
    /// Delete the selected Close meeting.
    pub fn delete_meeting(self: &Arc<Self>) -> DeleteMeetingOperation {
        RecordDeletion {
            client: self.clone(),
            definition: definitions::DeleteMeeting::definition,
            collection: "/activity/meeting/",
            prefix: "acti_",
            validation_message: "meetingId is invalid",
            identifier: |input| &input.meeting_id,
            result: |meeting_id| DeletedMeeting { meeting_id },
        }
    }
}
/// Configure the deleteMeeting Step and its deleted branch.
pub fn new_delete_meeting_step<I>(
    config: MutationStepConfig<I, DeleteMeetingOperation>,
) -> Result<MutationStep<I, DeleteMeetingOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}
