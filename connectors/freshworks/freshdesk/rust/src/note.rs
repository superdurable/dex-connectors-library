// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::dispatch::{LimitedWrite, ReadBack, escape_html, invalid_response, read_back_error};
use crate::generated_definitions::AddNote;
use crate::tickets::{ConversationWire, TicketConversation};
use crate::{Client, Credentials};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{sync::Arc, time::Instant};

/// A private note or a public reply to a Freshdesk ticket.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddNoteInput {
    /// Positive ticket ID.
    pub ticket_id: i64,
    /// Plain text, escaped as HTML before sending.
    pub body: String,
    /// Whether Freshdesk should email the response to the requester. False adds a private note.
    pub is_public_reply: bool,
}

/// The note or reply Freshdesk added.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct AddNoteOutput {
    /// Added conversation.
    pub conversation: TicketConversation,
}

/// Adds a conversation and limits retries that could duplicate it.
pub struct AddNoteOperation(Arc<Client>);

impl Client {
    /// Bind the addNote operation.
    pub fn add_note(self: &Arc<Self>) -> AddNoteOperation {
        AddNoteOperation(self.clone())
    }
}

/// Bind addNote to a Dex Step and its configured branches.
pub fn new_add_note_step<Input>(
    config: MutationStepConfig<Input, AddNoteOperation>,
) -> Result<MutationStep<Input, AddNoteOperation>, ValidationError> {
    if config.connection.provider != "freshdesk" {
        return Err(ValidationError::new(
            "Freshdesk connection provider differs",
        ));
    }
    MutationStep::new(config)
}

impl Mutation for AddNoteOperation {
    type Input = AddNoteInput;
    type Output = AddNoteOutput;

    fn definition(&self) -> MutationDefinition {
        AddNote::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<AddNoteOutput> {
        const OPERATION: &str = "addNote";
        if input.ticket_id < 1 || input.body.trim().is_empty() {
            return MutationAttempt::branch(
                "defect",
                AddNoteOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "freshdesk",
                    OPERATION,
                    "Ticket ID and note body are required",
                )),
            );
        }
        let mut payload = json!({"body": escape_html(&input.body)});
        let route = if input.is_public_reply {
            "reply"
        } else {
            payload["private"] = json!(true);
            "notes"
        };
        let path = format!("/tickets/{}/{route}", input.ticket_id);
        let body = serde_json::to_vec(&payload).expect("serializable Freshdesk note fields");
        LimitedWrite {
            operation: OPERATION,
            branch: "added",
            can_return_not_found: true,
            timeout: self.definition().step_defaults.execute_method_timeout,
            path: &path,
            body: &body,
        }
        .execute(
            &self.0,
            call,
            |body| {
                let conversation = decode_conversation(serde_json::from_slice(body).ok()?, input)?;
                let id = conversation.id;
                Some((AddNoteOutput { conversation }, id))
            },
            |key, id, deadline| read_conversation(&self.0, input, key, id, deadline),
        )
    }
}

fn read_conversation(
    client: &Client,
    input: &AddNoteInput,
    key: &Credentials,
    id: i64,
    deadline: Instant,
) -> ReadBack<AddNoteOutput> {
    let path = format!("/tickets/{}/conversations", input.ticket_id);
    for page in 1..=10 {
        let reply = client.exchange(
            "GET",
            &path,
            &[("page", &page.to_string()), ("per_page", "100")],
            None,
            key,
            deadline,
        );
        if let Some(error) = reply.error {
            return Err(read_back_error(&reply.reply, id, error));
        }
        let invalid_page = || {
            read_back_error(
                &reply.reply,
                id,
                invalid_response(
                    "Freshdesk returned an invalid conversation page during read-back",
                ),
            )
        };
        let rows = serde_json::from_slice::<Option<Vec<Value>>>(&reply.reply.body)
            .map_err(|_| invalid_page())?
            .unwrap_or_default();
        if let Some(row) = rows
            .into_iter()
            .find(|row| row.get("id").and_then(Value::as_i64) == Some(id))
        {
            let conversation = decode_conversation(row, input).ok_or_else(invalid_page)?;
            return Ok((
                AddNoteOutput { conversation },
                reply.reply.receipt(Some(id)),
            ));
        }
        if !reply.reply.has_next_page() {
            return Err(read_back_error(
                &reply.reply,
                id,
                invalid_response("Freshdesk did not list the accepted conversation"),
            ));
        }
    }
    Err(Box::new((
        invalid_response("Freshdesk did not list the accepted conversation within ten pages"),
        Receipt {
            provider_object_id: id.to_string(),
            ..Receipt::default()
        },
    )))
}

fn decode_conversation(value: Value, input: &AddNoteInput) -> Option<TicketConversation> {
    let private = value.get("private").and_then(Value::as_bool);
    let (_, mut conversation) = serde_json::from_value::<ConversationWire>(value)
        .ok()?
        .decode()?;
    if conversation.ticket_id != 0 && conversation.ticket_id != input.ticket_id {
        return None;
    }
    conversation.ticket_id = input.ticket_id;
    conversation.source = if input.is_public_reply { 0 } else { 2 };
    conversation.is_private = !input.is_public_reply && private.unwrap_or(true);
    Some(conversation)
}
