// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, ReplyToMessageInput, SendMessageInput, SentMessage, generated_definitions, requests,
    results,
    transport::{Outcome, PROVIDER, Response, Session, failure, object_receipt},
    updates::is_definite_refusal,
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::Arc;

const SEND: &str = "sendMessage";
const REPLY: &str = "replyToMessage";
const MARKER_PROPERTY: &str =
    "String {194d4363-ceb1-4554-8c26-1077f4961682} Name DexStepIdempotencyKey";
const DRAFT_PROPERTIES: &str = concat!(
    "id,isDraft,subject,toRecipients,ccRecipients,bccRecipients,internetMessageId,",
    "conversationId,parentFolderId,createdDateTime,sentDateTime"
);
const CONFIRMATION_DELAY_SECONDS: f64 = 3.0;

impl Client {
    /// Bind a plain-text send using a draft and a durable send checkpoint.
    pub fn send_message(self: &Arc<Self>) -> SendMessageOperation {
        SendMessageOperation(self.clone())
    }

    /// Bind a threaded reply using an Outlook reply draft and a durable send checkpoint.
    pub fn reply_to_message(self: &Arc<Self>) -> ReplyToMessageOperation {
        ReplyToMessageOperation(self.clone())
    }
}

/// Send a new Outlook Mail message through a bound client.
pub struct SendMessageOperation(Arc<Client>);

impl Mutation for SendMessageOperation {
    type Input = SendMessageInput;
    type Output = SentMessage;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::SendMessage::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        if !valid_send(input) {
            return invalid_input(SEND);
        }
        deliver(&self.0, call, SEND, DraftRequest::New(input))
    }
}

/// Send a threaded Outlook Mail reply through a bound client.
pub struct ReplyToMessageOperation(Arc<Client>);

impl Mutation for ReplyToMessageOperation {
    type Input = ReplyToMessageInput;
    type Output = SentMessage;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::ReplyToMessage::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let message_id = input.message_id.trim();
        if !requests::is_id(message_id) || !valid_body(&input.text) {
            return invalid_input(REPLY);
        }
        let action = if input.is_reply_all {
            "createReplyAll"
        } else {
            "createReply"
        };
        let path = format!("{}/{action}", requests::message_path(message_id));
        deliver(
            &self.0,
            call,
            REPLY,
            DraftRequest::Reply {
                path,
                text: &input.text,
            },
        )
    }
}

/// Build a send Step bound to a Microsoft Outlook Mail connection.
pub fn new_send_message_step<I>(
    config: MutationStepConfig<I, SendMessageOperation>,
) -> Result<MutationStep<I, SendMessageOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new(
            "Outlook Mail connection provider differs",
        ));
    }
    MutationStep::new(config)
}

/// Build a threaded reply Step bound to a Microsoft Outlook Mail connection.
pub fn new_reply_to_message_step<I>(
    config: MutationStepConfig<I, ReplyToMessageOperation>,
) -> Result<MutationStep<I, ReplyToMessageOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new(
            "Outlook Mail connection provider differs",
        ));
    }
    MutationStep::new(config)
}

fn valid_send(input: &SendMessageInput) -> bool {
    !input.to.is_empty()
        && input.to.len() + input.cc.len() + input.bcc.len() <= 500
        && [&input.to, &input.cc, &input.bcc, &input.reply_to]
            .into_iter()
            .flatten()
            .all(|address| requests::is_bare_address(address))
        && !input.subject.trim().is_empty()
        && input.subject.chars().count() <= 255
        && !input
            .subject
            .chars()
            .any(|character| character < ' ' || character == '\u{7f}')
        && valid_body(&input.text)
}

fn valid_body(text: &str) -> bool {
    !text.trim().is_empty() && text.len() <= 512 * 1024
}

fn invalid_input(operation: &str) -> MutationAttempt<SentMessage> {
    MutationAttempt::branch(
        "defect",
        SentMessage::default(),
        Receipt::default(),
        Some(failure(
            operation,
            FailureKind::Validation,
            "Invalid Outlook Mail send input",
        )),
    )
}

enum DraftRequest<'a> {
    New(&'a SendMessageInput),
    Reply { path: String, text: &'a str },
}

impl DraftRequest<'_> {
    fn create(&self, session: &mut Session<'_>, call: &Call<'_>, marker: &str) -> Response {
        match self {
            Self::New(input) => {
                session.write(call, "POST", "/messages", Some(&new_message(input, marker)))
            }
            Self::Reply { path, text } => {
                session.write(call, "POST", path, Some(&json!({"comment": text})))
            }
        }
    }

    fn is_reply(&self) -> bool {
        matches!(self, Self::Reply { .. })
    }
}

fn new_message(input: &SendMessageInput, marker: &str) -> Value {
    let mut body = marker_payload(marker);
    body["subject"] = json!(input.subject);
    body["body"] = json!({"contentType": "text", "content": input.text});
    for (field, addresses) in [
        ("toRecipients", &input.to),
        ("ccRecipients", &input.cc),
        ("bccRecipients", &input.bcc),
        ("replyTo", &input.reply_to),
    ] {
        if !addresses.is_empty() {
            body[field] = Value::Array(
                addresses
                    .iter()
                    .map(|address| json!({"emailAddress": {"name": "", "address": address}}))
                    .collect(),
            );
        }
    }
    body
}

fn marker_payload(marker: &str) -> Value {
    json!({"singleValueExtendedProperties": [{"id": MARKER_PROPERTY, "value": marker}]})
}

fn deliver(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    request: DraftRequest<'_>,
) -> MutationAttempt<SentMessage> {
    let key = call.idempotency_key.as_str();
    if key.is_empty()
        || key.len() > 128
        || !key
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || b"._:-".contains(&byte))
    {
        return MutationAttempt::branch(
            "defect",
            SentMessage::default(),
            Receipt::default(),
            Some(failure(
                operation,
                FailureKind::LocalDefect,
                "The Outlook Mail draft has no usable idempotency key",
            )),
        );
    }
    let Ok(checkpoint) = Checkpoint::read(call) else {
        return MutationAttempt::retry(
            failure(
                operation,
                FailureKind::Availability,
                "Dex could not read the Outlook Mail send checkpoint",
            ),
            0.0,
        );
    };
    let prior_sends = checkpoint.as_ref().map_or(0, Checkpoint::prior_sends);
    let marker = format!("dex-{key}");
    let session = match client.open(call) {
        Ok(session) => session,
        Err(response) => {
            return before_dispatch(
                operation,
                request.is_reply(),
                prior_sends,
                &response,
                pending(&marker, ""),
                Receipt::default(),
            );
        }
    };
    let mut delivery = Delivery {
        call,
        session,
        operation,
        marker,
        request,
        prior_sends,
    };
    match checkpoint.filter(|checkpoint| requests::is_id(&checkpoint.draft_id)) {
        Some(checkpoint) => delivery.resume(&checkpoint),
        None => delivery.find_or_create(),
    }
}

struct Delivery<'a> {
    call: &'a Call<'a>,
    session: Session<'a>,
    operation: &'a str,
    marker: String,
    request: DraftRequest<'a>,
    prior_sends: u32,
}

impl Delivery<'_> {
    fn resume(&mut self, checkpoint: &Checkpoint) -> MutationAttempt<SentMessage> {
        let path = requests::message_path(&checkpoint.draft_id);
        let response = self.session.get(
            self.call,
            &requests::with_query(&path, &[("$select", DRAFT_PROPERTIES)]),
            false,
            false,
        );
        if response.outcome == Outcome::MissingItem {
            return self.find_or_create();
        }
        let receipt = response.receipt(self.call, &checkpoint.draft_id);
        if response.outcome != Outcome::Success {
            let value = pending(&self.marker, &checkpoint.draft_id);
            if checkpoint.phase == Phase::Dispatched && !can_retry(&response) {
                return MutationAttempt::uncertain(
                    value,
                    self.problem(
                        response.failure.expect("failed draft read"),
                        "The Outlook Mail send could not be confirmed",
                    ),
                    receipt,
                );
            }
            return self.before_dispatch(&response, value, receipt);
        }
        let Some(draft) = results::read_draft(&response.body) else {
            return self.retry_invalid_draft();
        };
        if !draft.is_draft {
            let receipt = if checkpoint.phase == Phase::Dispatched {
                receipt
            } else {
                response.receipt(self.call, &draft.message.message_id)
            };
            return MutationAttempt::branch(
                "sent",
                draft.result(&self.marker, true),
                receipt,
                None,
            );
        }
        self.dispatch(&draft)
    }

    fn find_or_create(&mut self) -> MutationAttempt<SentMessage> {
        let filter = format!(
            "singleValueExtendedProperties/Any(ep: ep/id eq '{MARKER_PROPERTY}' and ep/value eq '{}')",
            self.marker
        );
        let path = requests::with_query(
            "/messages",
            &[
                ("$filter", &filter),
                ("$select", DRAFT_PROPERTIES),
                ("$top", "10"),
            ],
        );
        let lookup = self.session.get(self.call, &path, false, false);
        if lookup.outcome != Outcome::Success {
            return self.before_dispatch(
                &lookup,
                pending(&self.marker, ""),
                lookup.receipt(self.call, ""),
            );
        }
        match results::find_draft(&lookup.body) {
            None => self.retry_invalid_draft(),
            Some(Some(draft)) if !draft.is_draft => MutationAttempt::branch(
                "sent",
                draft.result(&self.marker, true),
                lookup.receipt(self.call, &draft.message.message_id),
                None,
            ),
            Some(Some(draft)) => self.dispatch(&draft),
            Some(None) => self.create_then_dispatch(),
        }
    }

    fn create_then_dispatch(&mut self) -> MutationAttempt<SentMessage> {
        let created = self
            .request
            .create(&mut self.session, self.call, &self.marker);
        let is_reply = self.request.is_reply();
        if is_reply && created.outcome == Outcome::Invalid {
            return self.unusable_reply(&created);
        }
        if created.outcome != Outcome::Success {
            return self.before_dispatch(
                &created,
                pending(&self.marker, ""),
                created.receipt(self.call, ""),
            );
        }
        let draft = match results::read_draft(&created.body) {
            Some(draft) if !is_reply || !draft.message.recipients.is_empty() => draft,
            _ if is_reply => return self.unusable_reply(&created),
            _ => return self.retry_invalid_draft(),
        };
        let id = &draft.message.message_id;
        self.remember_draft(id);
        if is_reply {
            let marked = self.session.write(
                self.call,
                "PATCH",
                &requests::message_path(id),
                Some(&marker_payload(&self.marker)),
            );
            if marked.outcome == Outcome::MissingItem {
                return MutationAttempt::retry(
                    self.problem(
                        FailureKind::NotFound,
                        "The Outlook Mail reply draft disappeared",
                    ),
                    0.0,
                );
            }
            if marked.outcome != Outcome::Success {
                return self.before_dispatch(
                    &marked,
                    draft.result(&self.marker, false),
                    marked.receipt(self.call, id),
                );
            }
        }
        self.dispatch(&draft)
    }

    fn dispatch(&mut self, draft: &results::Draft) -> MutationAttempt<SentMessage> {
        let value = draft.result(&self.marker, false);
        let id = &draft.message.message_id;
        if self.prior_sends >= self.call.max_sends() {
            let receipt = object_receipt(self.call, id);
            return MutationAttempt::uncertain(value, self.problem(FailureKind::Transport,
                "The Outlook Mail send cap was reached before the earlier dispatch could be confirmed"), receipt);
        }
        if Checkpoint::record(self.call, Phase::Dispatched, id, self.prior_sends + 1).is_err() {
            return MutationAttempt::retry(
                self.problem(
                    FailureKind::Availability,
                    "Dex could not record the Outlook Mail send checkpoint",
                ),
                0.0,
            );
        }
        let response = self.session.write(
            self.call,
            "POST",
            &format!("{}/send", requests::message_path(id)),
            None,
        );
        let receipt = response.receipt(self.call, id);
        if (200..300).contains(&response.status) {
            return MutationAttempt::branch("sent", value, receipt, None);
        }
        let problem = self.problem(
            response.failure.expect("failed draft dispatch"),
            "Microsoft Graph could not confirm the draft send",
        );
        if matches!(response.status, 429 | 503)
            || response.status == 0 && response.outcome == Outcome::Retry
        {
            self.remember_draft(id);
            return MutationAttempt::retry(problem, response.retry_after);
        }
        let is_definite = if response.status == 0 {
            response.outcome == Outcome::Defect
        } else {
            is_definite_refusal(response.status)
        };
        if is_definite && self.prior_sends == 0 {
            self.remember_draft(id);
            return MutationAttempt::branch("providerRejected", value, receipt, Some(problem));
        }
        MutationAttempt::retry(problem, CONFIRMATION_DELAY_SECONDS)
    }

    fn unusable_reply(&self, response: &Response) -> MutationAttempt<SentMessage> {
        let receipt = response.receipt(self.call, "");
        let value = pending(&self.marker, "");
        let problem = self.problem(
            FailureKind::Protocol,
            "Microsoft Graph created a reply draft without usable data",
        );
        if self.prior_sends > 0 {
            MutationAttempt::uncertain(value, problem, receipt)
        } else {
            MutationAttempt::branch("providerRejected", value, receipt, Some(problem))
        }
    }

    fn before_dispatch(
        &self,
        response: &Response,
        value: SentMessage,
        receipt: Receipt,
    ) -> MutationAttempt<SentMessage> {
        before_dispatch(
            self.operation,
            self.request.is_reply(),
            self.prior_sends,
            response,
            value,
            receipt,
        )
    }

    fn retry_invalid_draft(&self) -> MutationAttempt<SentMessage> {
        MutationAttempt::retry(
            self.problem(
                FailureKind::Protocol,
                "Microsoft Graph returned invalid draft data",
            ),
            0.0,
        )
    }

    fn problem(&self, kind: FailureKind, message: &str) -> dex_connectors_sdk::Failure {
        failure(self.operation, kind, message)
    }

    fn remember_draft(&self, id: &str) {
        // A failed checkpoint leaves the earlier dispatch record or the provider's draft marker.
        let _ = Checkpoint::record(self.call, Phase::DraftReady, id, self.prior_sends);
    }
}

fn before_dispatch(
    operation: &str,
    is_reply: bool,
    prior_sends: u32,
    response: &Response,
    value: SentMessage,
    receipt: Receipt,
) -> MutationAttempt<SentMessage> {
    let problem = failure(
        operation,
        response.failure.expect("failed draft request"),
        "Microsoft Graph could not prepare or confirm the draft send",
    );
    if can_retry(response) {
        return MutationAttempt::retry(problem, response.retry_after);
    }
    if prior_sends > 0 {
        return MutationAttempt::uncertain(value, problem, receipt);
    }
    let branch = match response.outcome {
        Outcome::Defect => "defect",
        Outcome::MissingItem if is_reply => "notFound",
        _ => "providerRejected",
    };
    MutationAttempt::branch(branch, value, receipt, Some(problem))
}

fn can_retry(response: &Response) -> bool {
    matches!(
        response.outcome,
        Outcome::Retry | Outcome::Ambiguous | Outcome::Invalid
    )
}

fn pending(marker: &str, id: &str) -> SentMessage {
    SentMessage {
        message_id: id.into(),
        idempotency_marker: marker.into(),
        ..SentMessage::default()
    }
}

#[derive(Clone, Copy, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
enum Phase {
    DraftReady,
    #[serde(rename = "sendDispatched")]
    Dispatched,
}

#[derive(Deserialize, Serialize)]
struct Checkpoint {
    #[serde(rename = "outlookMailSendPhase")]
    phase: Phase,
    #[serde(rename = "outlookMailDraftMessageId", default)]
    draft_id: String,
    #[serde(
        rename = "outlookMailSendCount",
        skip_serializing_if = "Option::is_none"
    )]
    sends: Option<u32>,
}

impl Checkpoint {
    fn read(call: &Call<'_>) -> Result<Option<Self>, String> {
        call.last_heartbeat_value()?
            .map(|checkpoint| {
                serde_json::from_value(checkpoint)
                    .map_err(|_| "Invalid Outlook Mail send checkpoint".into())
            })
            .transpose()
    }

    fn prior_sends(&self) -> u32 {
        let count = self.sends.unwrap_or_default();
        if self.phase == Phase::Dispatched {
            count.max(1)
        } else {
            count
        }
    }

    fn record(call: &Call<'_>, phase: Phase, id: &str, sends: u32) -> Result<(), String> {
        let checkpoint = Self {
            phase,
            draft_id: id.into(),
            sends: (sends > 0).then_some(sends),
        };
        call.record_heartbeat_value(json!(checkpoint))
    }
}
