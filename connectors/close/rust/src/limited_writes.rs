// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions as definitions, models::*, responses, writes::definite_refusal,
};
use dex_connectors_sdk::{
    self as sdk, Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, SecretString, ValidationError,
    providerhttp,
    singledispatch::{DecisionKind, Fence},
};
use std::{sync::Arc, time::SystemTime};

/// A bounded Close creation or draft send that checks for confirmation before repeating a write.
pub struct LimitedRecordWrite<I, O> {
    client: Arc<Client>,
    definition: fn() -> MutationDefinition,
    collection: &'static str,
    prefix: &'static str,
    branch: &'static str,
    decode: fn(&[u8]) -> Option<O>,
    action: DispatchAction<I, O>,
}
enum DispatchAction<I, O> {
    Create {
        encode: fn(&I) -> Option<Vec<u8>>,
        identifier: fn(&O) -> &str,
    },
    SendDraft {
        identifier: fn(&I) -> &str,
        status: fn(&O) -> &str,
    },
}
impl<I, O: sdk::dex_sdk::Value + Default + Clone> Mutation for LimitedRecordWrite<I, O> {
    type Input = I;
    type Output = O;
    fn definition(&self) -> MutationDefinition {
        (self.definition)()
    }
    fn idempotency_key(&self, id: &CallId, _: &I) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }
    fn invoke(&self, call: &Call<'_>, input: &I) -> MutationAttempt<O> {
        let definition = self.definition();
        let operation = &definition.operation.operation_id;
        let failure = |kind, message| Failure::new(kind, "close", operation, message);
        let retry = |kind, message| MutationAttempt::retry(failure(kind, message), 0.0);
        let uncertain = |kind, message| {
            MutationAttempt::uncertain(O::default(), failure(kind, message), Receipt::default())
        };
        let failed = |branch, kind, message| {
            MutationAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let (method, path, body) = match self.action {
            DispatchAction::Create { encode, .. } => match encode(input) {
                Some(body) => ("POST", self.collection.to_owned(), body),
                None => {
                    return failed(
                        "defect",
                        FailureKind::Validation,
                        "Invalid Close creation fields",
                    );
                }
            },
            DispatchAction::SendDraft { identifier, .. } => {
                match responses::detail_path(self.collection, identifier(input), self.prefix) {
                    Some(path) => ("PUT", path, br#"{"status":"outbox"}"#.to_vec()),
                    None => {
                        return failed("defect", FailureKind::Validation, "Invalid Close draft ID");
                    }
                }
            }
        };
        let Ok(fence) = Fence::new_requiring_dispatch_checkpoint(
            call,
            definition.step_defaults.execute_method_timeout,
            call.max_sends(),
        ) else {
            return failed("defect", FailureKind::LocalDefect, "Invalid dispatch fence");
        };
        let decision = fence.decide();
        if decision.kind == DecisionKind::FailClosed {
            return retry(
                FailureKind::Transport,
                "Dispatch checkpoint could not be trusted",
            );
        }
        let prior = decision.prior_send_upper_bound;
        let key = match self.client.resolve_key(call) {
            Ok(key) => key,
            Err(_) if prior > 0 => {
                return retry(FailureKind::Transport, "Earlier write remains unconfirmed");
            }
            Err(_) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials unavailable",
                );
            }
        };
        let saved = decision
            .marker
            .as_ref()
            .map(|m| m.provider_id.as_str())
            .unwrap_or_default();
        let lookup = match self.action {
            DispatchAction::Create { .. } if !saved.is_empty() => {
                match responses::detail_path(self.collection, saved, self.prefix) {
                    Some(path) => Some(path),
                    None => return uncertain(FailureKind::Protocol, "Invalid saved provider ID"),
                }
            }
            DispatchAction::SendDraft { .. } if prior > 0 => Some(path.clone()),
            _ => None,
        };
        if let Some(lookup) = lookup {
            match self.read_back(&key, &lookup) {
                Ok(Some(record)) if self.confirmed(&record) => return self.accepted(record),
                Ok(None) if matches!(self.action, DispatchAction::SendDraft { .. }) => {
                    return uncertain(
                        FailureKind::NotFound,
                        "Draft disappeared after a possible send",
                    );
                }
                Err(()) => return retry(FailureKind::Availability, "Write read-back unavailable"),
                _ => {}
            }
        }
        if decision.kind == DecisionKind::ReadBackRequired {
            return uncertain(FailureKind::Transport, "Earlier write cannot be confirmed");
        }
        let unknown = |kind, message| {
            if prior + 1 < call.max_sends() {
                retry(kind, message)
            } else {
                uncertain(kind, message)
            }
        };
        let request = self.client.request(method, &path, &key, Some(body));
        let mut response = match fence
            .dispatch(|deadline| self.client.http.send_traced_before(&request, deadline))
        {
            Err(_) => return retry(FailureKind::Availability, "Write was not dispatched"),
            Ok(Err(error)) if error.is_provably_not_sent() => {
                if fence.record_can_resend().is_err() {
                    return retry(FailureKind::Availability, "Dispatch checkpoint unavailable");
                }
                return retry(FailureKind::Transport, "Write was not dispatched");
            }
            Ok(Err(_)) => return unknown(FailureKind::Transport, "Write outcome is unknown"),
            Ok(Ok(response)) => response,
        };
        let status = response.status();
        if matches!(status, 429 | 503) {
            if fence.record_can_resend().is_err() {
                return retry(FailureKind::Availability, "Retry checkpoint unavailable");
            }
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return MutationAttempt::retry(
                failure(
                    if status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    "Provider did not process write",
                ),
                delay,
            );
        }
        if status == 408 || status >= 500 {
            return unknown(FailureKind::Availability, "Write outcome is unknown");
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes);
        if !(status == 200 || status == 201 && matches!(self.action, DispatchAction::Create { .. }))
        {
            if prior == 0 && bytes.is_ok_and(|body| definite_refusal(status, &body)) {
                if fence.record_can_resend().is_err() {
                    return retry(FailureKind::Availability, "Refusal checkpoint unavailable");
                }
                let kind = match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return failed("providerRejected", kind, "Provider rejected write");
            }
            return retry(FailureKind::Transport, "Write outcome is unknown");
        }
        let Ok(bytes) = bytes else {
            return unknown(FailureKind::Transport, "Write response was interrupted");
        };
        let Some(record) = (self.decode)(&bytes) else {
            return unknown(FailureKind::Protocol, "Provider did not confirm write");
        };
        if !self.confirmed(&record) {
            return unknown(FailureKind::Protocol, "Provider did not confirm draft send");
        }
        if let DispatchAction::Create { identifier, .. } = self.action {
            // The response confirms creation even when its ID cannot be checkpointed.
            let _ = fence.record_provider_id(identifier(&record));
        }
        self.accepted(record)
    }
}
impl<I, O> LimitedRecordWrite<I, O> {
    fn confirmed(&self, value: &O) -> bool {
        match self.action {
            DispatchAction::Create { .. } => true,
            DispatchAction::SendDraft { status, .. } => matches!(status(value), "outbox" | "sent"),
        }
    }
    fn accepted(&self, value: O) -> MutationAttempt<O> {
        MutationAttempt::branch(self.branch, value, Receipt::default(), None)
    }
    fn read_back(&self, key: &SecretString, path: &str) -> Result<Option<O>, ()> {
        let request = self.client.request("GET", path, key, None);
        let mut response = self.client.http.send_traced(&request).map_err(|_| ())?;
        match response.status() {
            404 => Ok(None),
            200 => {
                let body =
                    providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes)
                        .map_err(|_| ())?;
                (self.decode)(&body).map(Some).ok_or(())
            }
            _ => Err(()),
        }
    }
}

/// Create a Close lead.
pub type CreateLeadOperation = LimitedRecordWrite<CreateLeadInput, Lead>;
impl Client {
    /// Create a Close lead.
    pub fn create_lead(self: &Arc<Self>) -> CreateLeadOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::CreateLead::definition,
            collection: "/lead/",
            prefix: "lead_",
            branch: "created",
            decode: |body| responses::record(body, responses::lead_detail),
            action: DispatchAction::Create {
                encode: crate::creation_fields::create_lead,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the createLead Step to its Close connection and branch targets.
pub fn new_create_lead_step<I>(
    config: MutationStepConfig<I, CreateLeadOperation>,
) -> Result<MutationStep<I, CreateLeadOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Create a Close contact.
pub type CreateContactOperation = LimitedRecordWrite<CreateContactInput, Contact>;
impl Client {
    /// Create a Close contact.
    pub fn create_contact(self: &Arc<Self>) -> CreateContactOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::CreateContact::definition,
            collection: "/contact/",
            prefix: "cont_",
            branch: "created",
            decode: |body| responses::record(body, responses::contact),
            action: DispatchAction::Create {
                encode: crate::creation_fields::create_contact,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the createContact Step to its Close connection and branch targets.
pub fn new_create_contact_step<I>(
    config: MutationStepConfig<I, CreateContactOperation>,
) -> Result<MutationStep<I, CreateContactOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Create a Close opportunity.
pub type CreateOpportunityOperation = LimitedRecordWrite<CreateOpportunityInput, Opportunity>;
impl Client {
    /// Create a Close opportunity.
    pub fn create_opportunity(self: &Arc<Self>) -> CreateOpportunityOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::CreateOpportunity::definition,
            collection: "/opportunity/",
            prefix: "oppo_",
            branch: "created",
            decode: |body| responses::record(body, responses::opportunity),
            action: DispatchAction::Create {
                encode: crate::creation_fields::create_opportunity,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the createOpportunity Step to its Close connection and branch targets.
pub fn new_create_opportunity_step<I>(
    config: MutationStepConfig<I, CreateOpportunityOperation>,
) -> Result<MutationStep<I, CreateOpportunityOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Create a Close task.
pub type CreateTaskOperation = LimitedRecordWrite<CreateTaskInput, Task>;
impl Client {
    /// Create a Close task.
    pub fn create_task(self: &Arc<Self>) -> CreateTaskOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::CreateTask::definition,
            collection: "/task/",
            prefix: "task_",
            branch: "created",
            decode: |body| responses::record(body, responses::task),
            action: DispatchAction::Create {
                encode: crate::creation_fields::create_task,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the createTask Step to its Close connection and branch targets.
pub fn new_create_task_step<I>(
    config: MutationStepConfig<I, CreateTaskOperation>,
) -> Result<MutationStep<I, CreateTaskOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Create a Close note.
pub type CreateNoteOperation = LimitedRecordWrite<CreateNoteInput, Note>;
impl Client {
    /// Create a Close note.
    pub fn create_note(self: &Arc<Self>) -> CreateNoteOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::CreateNote::definition,
            collection: "/activity/note/",
            prefix: "acti_",
            branch: "created",
            decode: |body| responses::record(body, responses::note),
            action: DispatchAction::Create {
                encode: crate::creation_fields::create_note,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the createNote Step to its Close connection and branch targets.
pub fn new_create_note_step<I>(
    config: MutationStepConfig<I, CreateNoteOperation>,
) -> Result<MutationStep<I, CreateNoteOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Log a Close call.
pub type LogCallOperation = LimitedRecordWrite<LogCallInput, CallActivity>;
impl Client {
    /// Log a Close call.
    pub fn log_call(self: &Arc<Self>) -> LogCallOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::LogCall::definition,
            collection: "/activity/call/",
            prefix: "acti_",
            branch: "logged",
            decode: |body| responses::record(body, responses::call_activity),
            action: DispatchAction::Create {
                encode: crate::creation_fields::log_call,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the logCall Step to its Close connection and branch targets.
pub fn new_log_call_step<I>(
    config: MutationStepConfig<I, LogCallOperation>,
) -> Result<MutationStep<I, LogCallOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Create a Close email.
pub type CreateEmailOperation = LimitedRecordWrite<CreateEmailInput, EmailActivity>;
impl Client {
    /// Create a Close email.
    pub fn create_email(self: &Arc<Self>) -> CreateEmailOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::CreateEmail::definition,
            collection: "/activity/email/",
            prefix: "acti_",
            branch: "created",
            decode: |body| responses::record(body, responses::email_activity),
            action: DispatchAction::Create {
                encode: crate::creation_fields::create_email,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the createEmail Step to its Close connection and branch targets.
pub fn new_create_email_step<I>(
    config: MutationStepConfig<I, CreateEmailOperation>,
) -> Result<MutationStep<I, CreateEmailOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Send the selected Close Email draft.
pub type SendEmailDraftOperation = LimitedRecordWrite<SendEmailDraftInput, EmailActivity>;
impl Client {
    /// Send the selected Close Email draft.
    pub fn send_email_draft(self: &Arc<Self>) -> SendEmailDraftOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::SendEmailDraft::definition,
            collection: "/activity/email/",
            prefix: "acti_",
            branch: "sent",
            decode: |body| responses::record(body, responses::email_activity),
            action: DispatchAction::SendDraft {
                identifier: |i| &i.email_id,
                status: |r| &r.status,
            },
        }
    }
}
/// Bind the sendEmailDraft Step to its Close connection and branch targets.
pub fn new_send_email_draft_step<I>(
    config: MutationStepConfig<I, SendEmailDraftOperation>,
) -> Result<MutationStep<I, SendEmailDraftOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Create a Close sms.
pub type CreateSMSOperation = LimitedRecordWrite<CreateSMSInput, SMSActivity>;
impl Client {
    /// Create a Close sms.
    pub fn create_sms(self: &Arc<Self>) -> CreateSMSOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::CreateSMS::definition,
            collection: "/activity/sms/",
            prefix: "acti_",
            branch: "created",
            decode: |body| responses::record(body, responses::sms_activity),
            action: DispatchAction::Create {
                encode: crate::creation_fields::create_sms,
                identifier: |r| &r.id,
            },
        }
    }
}
/// Bind the createSMS Step to its Close connection and branch targets.
pub fn new_create_sms_step<I>(
    config: MutationStepConfig<I, CreateSMSOperation>,
) -> Result<MutationStep<I, CreateSMSOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}

/// Send the selected Close SMS draft.
pub type SendSMSDraftOperation = LimitedRecordWrite<SendSMSDraftInput, SMSActivity>;
impl Client {
    /// Send the selected Close SMS draft.
    pub fn send_sms_draft(self: &Arc<Self>) -> SendSMSDraftOperation {
        LimitedRecordWrite {
            client: self.clone(),
            definition: definitions::SendSMSDraft::definition,
            collection: "/activity/sms/",
            prefix: "acti_",
            branch: "sent",
            decode: |body| responses::record(body, responses::sms_activity),
            action: DispatchAction::SendDraft {
                identifier: |i| &i.sms_id,
                status: |r| &r.status,
            },
        }
    }
}
/// Bind the sendSMSDraft Step to its Close connection and branch targets.
pub fn new_send_sms_draft_step<I>(
    config: MutationStepConfig<I, SendSMSDraftOperation>,
) -> Result<MutationStep<I, SendSMSDraftOperation>, ValidationError> {
    if config.connection.provider != "close" {
        return Err(ValidationError::new("Close provider differs"));
    }
    MutationStep::new(config)
}
