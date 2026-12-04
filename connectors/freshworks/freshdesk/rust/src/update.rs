// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Client;
use crate::client::{Exchange, RequestError};
use crate::generated_definitions::UpdateTicket;
use crate::queries::valid_tags;
use crate::tickets::{Ticket, decode_ticket};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::{
    sync::Arc,
    time::{Duration, Instant},
};

/// Assigns fields, adds tags, or removes tags from a Freshdesk ticket.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateTicketInput {
    /// Positive ticket ID.
    pub ticket_id: i64,
    /// Freshdesk status, or zero to leave it unchanged.
    pub status: i64,
    /// Freshdesk priority, or zero to leave it unchanged.
    pub priority: i64,
    /// New assigned group, or zero to leave it unchanged.
    pub group_id: i64,
    /// New assigned agent, or zero to leave it unchanged.
    pub responder_id: i64,
    /// Tags to add without changing existing spelling.
    pub add_tags: Vec<String>,
    /// Tags to remove, matched case-insensitively.
    pub remove_tags: Vec<String>,
}

/// The ticket after its requested changes were applied.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct UpdateTicketOutput {
    /// Ticket after the change, or the ticket from the pre-write read.
    pub ticket: Ticket,
    /// Whether the ticket already held the requested values.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub was_already_applied: bool,
}

/// Safely repeats a read-before-write ticket update until it converges.
pub struct UpdateTicketOperation(Arc<Client>);

impl Client {
    /// Bind the ticket update operation.
    pub fn update_ticket(self: &Arc<Self>) -> UpdateTicketOperation {
        UpdateTicketOperation(self.clone())
    }
}

/// Bind updateTicket to a Dex Step and its configured branches.
pub fn new_update_ticket_step<Input>(
    config: MutationStepConfig<Input, UpdateTicketOperation>,
) -> Result<MutationStep<Input, UpdateTicketOperation>, ValidationError> {
    if config.connection.provider != "freshdesk" {
        return Err(ValidationError::new(
            "Freshdesk connection provider differs",
        ));
    }
    MutationStep::new(config)
}

const OPERATION: &str = "updateTicket";

impl Mutation for UpdateTicketOperation {
    type Input = UpdateTicketInput;
    type Output = UpdateTicketOutput;

    fn definition(&self) -> MutationDefinition {
        UpdateTicket::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<UpdateTicketOutput> {
        if !valid_input(input) {
            let error = RequestError::Branch(
                "defect",
                FailureKind::Validation,
                "Invalid Freshdesk ticket update fields",
            );
            return MutationAttempt::branch(
                "defect",
                UpdateTicketOutput::default(),
                Receipt::default(),
                Some(error.failure(OPERATION)),
            );
        }
        let deadline = Instant::now() + Duration::from_secs(29);
        let key = match self.0.resolve(call) {
            Ok(key) => key,
            Err(error @ RequestError::Branch(branch, ..)) if call.attempt().unwrap_or(1) == 1 => {
                return MutationAttempt::branch(
                    branch,
                    UpdateTicketOutput::default(),
                    Receipt::default(),
                    Some(error.failure(OPERATION)),
                );
            }
            Err(error) => return MutationAttempt::retry(error.failure(OPERATION), error.delay()),
        };
        let path = format!("/tickets/{}", input.ticket_id);
        let read = self.0.exchange("GET", &path, &[], None, &key, deadline);
        if let Some(attempt) =
            exchange_failure(&read, input.ticket_id, UpdateTicketOutput::default())
        {
            return attempt;
        }
        let Some(current) = decode_ticket(&read.reply.body, Some(input.ticket_id)) else {
            return retry_invalid_ticket();
        };
        let change = ticket_change(input, &current);
        if change.is_empty() {
            return MutationAttempt::branch(
                "updated",
                UpdateTicketOutput {
                    ticket: current,
                    was_already_applied: true,
                },
                read.reply.receipt(Some(input.ticket_id)),
                None,
            );
        }
        let body = serde_json::to_vec(&change).expect("serializable Freshdesk ticket changes");
        let write = self
            .0
            .exchange("PUT", &path, &[], Some(&body), &key, deadline);
        if let Some(attempt) = exchange_failure(
            &write,
            input.ticket_id,
            UpdateTicketOutput {
                ticket: current,
                was_already_applied: false,
            },
        ) {
            return attempt;
        }
        let Some(ticket) = decode_ticket(&write.reply.body, Some(input.ticket_id)) else {
            return retry_invalid_ticket();
        };
        MutationAttempt::branch(
            "updated",
            UpdateTicketOutput {
                ticket,
                was_already_applied: false,
            },
            write.reply.receipt(Some(input.ticket_id)),
            None,
        )
    }
}

fn exchange_failure(
    exchange: &Exchange,
    ticket_id: i64,
    value: UpdateTicketOutput,
) -> Option<MutationAttempt<UpdateTicketOutput>> {
    let error = exchange.error?.with_not_found(true);
    let failure = error.failure(OPERATION);
    Some(match error {
        RequestError::Branch(branch, ..) if exchange.definitely_refused() => {
            MutationAttempt::branch(
                branch,
                value,
                exchange.reply.receipt(Some(ticket_id)),
                Some(failure),
            )
        }
        _ => MutationAttempt::retry(failure, error.delay()),
    })
}

fn retry_invalid_ticket() -> MutationAttempt<UpdateTicketOutput> {
    let error = RequestError::Branch(
        "invalidResponse",
        FailureKind::Protocol,
        "Freshdesk returned an unusable ticket",
    );
    MutationAttempt::retry(error.failure(OPERATION), 0.0)
}

fn valid_input(input: &UpdateTicketInput) -> bool {
    input.ticket_id > 0
        && valid_assignment(
            input.status,
            input.priority,
            input.group_id,
            input.responder_id,
        )
        && valid_tags(&input.add_tags)
        && valid_tags(&input.remove_tags)
        && !input.add_tags.iter().any(|tag| {
            input
                .remove_tags
                .iter()
                .any(|other| other.eq_ignore_ascii_case(tag))
        })
        && (input.status != 0
            || input.priority != 0
            || input.group_id != 0
            || input.responder_id != 0
            || !input.add_tags.is_empty()
            || !input.remove_tags.is_empty())
}

pub(crate) fn valid_assignment(status: i64, priority: i64, group: i64, responder: i64) -> bool {
    (status == 0 || status >= 2) && (0..=4).contains(&priority) && group >= 0 && responder >= 0
}

fn ticket_change(input: &UpdateTicketInput, current: &Ticket) -> Map<String, Value> {
    let mut change = Map::new();
    for (field, desired, previous) in [
        ("status", input.status, current.status),
        ("priority", input.priority, current.priority),
        ("group_id", input.group_id, current.group_id),
        ("responder_id", input.responder_id, current.responder_id),
    ] {
        if desired != 0 && desired != previous {
            change.insert(field.into(), Value::from(desired));
        }
    }
    if !input.add_tags.is_empty() || !input.remove_tags.is_empty() {
        let mut tags: Vec<_> = current
            .tags
            .iter()
            .filter(|tag| {
                !input
                    .remove_tags
                    .iter()
                    .any(|removed| tag_matches(removed, tag))
            })
            .cloned()
            .collect();
        for tag in &input.add_tags {
            if !tags.iter().any(|existing| tag_matches(tag, existing)) {
                tags.push(tag.clone());
            }
        }
        if tags != current.tags {
            change.insert("tags".into(), serde_json::json!(tags));
        }
    }
    change
}

fn tag_matches(expected: &str, actual: &str) -> bool {
    if actual.is_ascii() {
        return expected.eq_ignore_ascii_case(actual);
    }
    Regex::new(&format!(r"(?i)\A{}\z", regex::escape(expected)))
        .is_ok_and(|pattern| pattern.is_match(actual))
}
