// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Client;
use crate::dispatch::{LimitedWrite, escape_html, invalid_response, read_back_error};
use crate::generated_definitions::CreateTicket;
use crate::queries::{valid_email, valid_tags};
use crate::tickets::{Ticket, decode_ticket};
use crate::update::valid_assignment;
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::sync::Arc;

/// The requester of a new ticket, identified by email.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct TicketRequesterInput {
    /// Bare email address of the contact.
    pub email: String,
    /// Name for a contact Freshdesk adds. Empty lets Freshdesk derive the name.
    #[serde(default)]
    pub name: String,
}

/// Creates one Freshdesk ticket with a plain-text description.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateTicketInput {
    /// Required subject.
    pub subject: String,
    /// Required plain-text description, escaped as HTML before sending.
    pub description: String,
    /// Existing or new requester.
    pub requester: TicketRequesterInput,
    /// Status, or zero for the provider default.
    pub status: i64,
    /// Priority, or zero for the provider default.
    pub priority: i64,
    /// Account-defined ticket type, or empty for none.
    pub r#type: String,
    /// Initial ticket tags.
    pub tags: Vec<String>,
    /// Optional group assignment, or zero for default routing.
    pub group_id: i64,
    /// Optional agent assignment, or zero for none.
    pub responder_id: i64,
}

/// The record Freshdesk created.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct CreateTicketOutput {
    /// Created ticket.
    pub ticket: Ticket,
}

/// Creates one ticket, bounding unknown sends with a durable checkpoint.
pub struct CreateTicketOperation(Arc<Client>);

impl Client {
    /// Bind the ticket creation operation.
    pub fn create_ticket(self: &Arc<Self>) -> CreateTicketOperation {
        CreateTicketOperation(self.clone())
    }
}

/// Bind createTicket to a Dex Step and its configured branches.
pub fn new_create_ticket_step<Input>(
    config: MutationStepConfig<Input, CreateTicketOperation>,
) -> Result<MutationStep<Input, CreateTicketOperation>, ValidationError> {
    if config.connection.provider != "freshdesk" {
        return Err(ValidationError::new(
            "Freshdesk connection provider differs",
        ));
    }
    MutationStep::new(config)
}

impl Mutation for CreateTicketOperation {
    type Input = CreateTicketInput;
    type Output = CreateTicketOutput;

    fn definition(&self) -> MutationDefinition {
        CreateTicket::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<CreateTicketOutput> {
        const OPERATION: &str = "createTicket";
        if !valid_input(input) {
            return MutationAttempt::branch(
                "defect",
                CreateTicketOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "freshdesk",
                    OPERATION,
                    "Invalid Freshdesk ticket fields",
                )),
            );
        }
        let body = payload(input);
        LimitedWrite {
            operation: OPERATION,
            branch: "created",
            can_return_not_found: false,
            timeout: self.definition().step_defaults.execute_method_timeout,
            path: "/tickets",
            body: &body,
        }
        .execute(
            &self.0,
            call,
            |body| {
                let ticket = decode_ticket(body, None)?;
                let id = ticket.id;
                Some((CreateTicketOutput { ticket }, id))
            },
            |key, id, deadline| {
                let read =
                    self.0
                        .exchange("GET", &format!("/tickets/{id}"), &[], None, key, deadline);
                if let Some(error) = read.error {
                    return Err(read_back_error(&read.reply, id, error));
                }
                let ticket = decode_ticket(&read.reply.body, Some(id)).ok_or_else(|| {
                    read_back_error(
                        &read.reply,
                        id,
                        invalid_response("Freshdesk read-back returned an invalid ticket"),
                    )
                })?;
                Ok((CreateTicketOutput { ticket }, read.reply.receipt(Some(id))))
            },
        )
    }
}

fn valid_input(input: &CreateTicketInput) -> bool {
    !input.subject.trim().is_empty()
        && !input.description.trim().is_empty()
        && valid_email(&input.requester.email)
        && input.requester.name == input.requester.name.trim()
        && input.r#type == input.r#type.trim()
        && input.r#type.len() <= 255
        && valid_assignment(
            input.status,
            input.priority,
            input.group_id,
            input.responder_id,
        )
        && valid_tags(&input.tags)
}

fn payload(input: &CreateTicketInput) -> Vec<u8> {
    let mut fields = serde_json::Map::from_iter([
        ("subject".into(), json!(input.subject)),
        ("description".into(), json!(escape_html(&input.description))),
        ("email".into(), json!(input.requester.email)),
    ]);
    for (name, value) in [("name", &input.requester.name), ("type", &input.r#type)] {
        if !value.is_empty() {
            fields.insert(name.into(), json!(value));
        }
    }
    for (name, value) in [
        ("status", input.status),
        ("priority", input.priority),
        ("group_id", input.group_id),
        ("responder_id", input.responder_id),
    ] {
        if value != 0 {
            fields.insert(name.into(), Value::from(value));
        }
    }
    if !input.tags.is_empty() {
        fields.insert("tags".into(), json!(input.tags));
    }
    serde_json::to_vec(&fields).expect("serializable Freshdesk ticket fields")
}
