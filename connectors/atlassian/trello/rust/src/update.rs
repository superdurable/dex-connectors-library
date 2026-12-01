// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Client;
use crate::cards::{Card, decode_card, parse_time, valid_id};
use crate::client::{BodyError, ReadError};
use crate::generated_definitions::UpdateCard;
use crate::queries::card_detail_path;
use crate::writes::{position_value, validated_ids, validation_failure};
use chrono::SecondsFormat;
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json};
use std::{
    sync::Arc,
    time::{Duration, Instant},
};

const OPERATION: &str = "updateCard";

/// Absolute changes to one card. Supply at least one change.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateCardInput {
    /// 24-character ID of the card.
    pub card_id: String,
    /// Destination list. Blank leaves it unchanged.
    pub list_id: String,
    /// Destination board. Set with the destination list for a cross-board move.
    pub board_id: String,
    /// Top, bottom, or a positive number. Blank leaves it to Trello.
    pub position: String,
    /// Archive with true, reopen with false, or leave unchanged with None.
    pub is_closed: Option<bool>,
    /// New RFC 3339 due date. Leave unset when clearing the date.
    pub due: Option<String>,
    /// Whether to clear the current due date.
    pub should_clear_due: bool,
    /// Whether the card's due date is complete. None leaves it unchanged.
    pub is_due_complete: Option<bool>,
    /// Replace all label IDs. An empty list clears them. None leaves them unchanged.
    pub label_ids: Option<Vec<String>>,
    /// Labels to append to the current set. Leave empty when replacing all labels.
    pub add_label_ids: Vec<String>,
    /// Labels to remove from the current set. Leave empty when replacing all labels.
    pub remove_label_ids: Vec<String>,
    /// Replace all member IDs. An empty list clears them. None leaves them unchanged.
    pub member_ids: Option<Vec<String>>,
}

/// Requested card ID and the confirmed card on the updated branch.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct UpdateCardOutput {
    /// Requested card ID.
    pub card_id: String,
    /// Card read after the update was applied.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub card: Option<Card>,
}

/// Updates a card and reads back the result before selecting the success branch.
pub struct UpdateCardOperation(Arc<Client>);

impl Client {
    /// Bind the updateCard operation.
    pub fn update_card(self: &Arc<Self>) -> UpdateCardOperation {
        UpdateCardOperation(self.clone())
    }
}

/// Bind updateCard to a Trello connection and declared Step branches.
pub fn new_update_card_step<Input>(
    config: MutationStepConfig<Input, UpdateCardOperation>,
) -> Result<MutationStep<Input, UpdateCardOperation>, ValidationError> {
    if config.connection.provider != "trello" {
        return Err(ValidationError::new("Trello connection provider differs"));
    }
    MutationStep::new(config)
}

impl Mutation for UpdateCardOperation {
    type Input = UpdateCardInput;
    type Output = UpdateCardOutput;

    fn definition(&self) -> MutationDefinition {
        UpdateCard::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let mut output = UpdateCardOutput {
            card_id: input.card_id.trim().into(),
            card: None,
        };
        let mut update = match CardUpdate::new(input) {
            Ok(update) => update,
            Err(message) => return validation_failure(OPERATION, output, message),
        };
        let credentials = match self.0.resolve(call) {
            Ok(credentials) => credentials,
            Err(error) => return read_failure(error, output, false),
        };
        let deadline = Instant::now()
            + self
                .definition()
                .step_defaults
                .execute_method_timeout
                .saturating_sub(Duration::from_secs(1));
        let detail_path = card_detail_path(&output.card_id);
        let read = || {
            let reply = self
                .0
                .get_with_credentials(&detail_path, &credentials, Some(deadline))?;
            let receipt = reply.receipt(input.card_id.trim());
            let card = decode_card(reply.document, true)
                .filter(|card| card.id.eq_ignore_ascii_case(input.card_id.trim()))
                .ok_or_else(ReadError::malformed)?;
            Ok((card, receipt))
        };
        if update.has_label_changes() {
            let (current, receipt) = match read() {
                Ok(current) => current,
                Err(error) => return read_failure(error, output, false),
            };
            if let Err(message) = update.resolve_label_changes(current) {
                return MutationAttempt::branch(
                    "defect",
                    output,
                    receipt,
                    Some(failure(FailureKind::Validation, message)),
                );
            }
        }
        let body = serde_json::to_vec(&update.fields).expect("serializable Trello update fields");
        let path = format!("/cards/{}", output.card_id);
        let exchange =
            match self
                .0
                .exchange("PUT", &path, &credentials, Some(&body), Some(deadline))
            {
                Ok(exchange) => exchange,
                Err(_) => {
                    return retry(
                        FailureKind::Transport,
                        "Trello update outcome is unknown",
                        0.0,
                    );
                }
            };
        let status = exchange.status;
        if !(200..=299).contains(&status) {
            let delay = exchange.delay;
            if status == 429 {
                return retry(
                    FailureKind::RateLimit,
                    "Trello rate limited the update",
                    if delay > 0.0 { delay } else { 10.0 },
                );
            }
            if matches!(
                exchange.document,
                Err(BodyError::TooLarge | BodyError::Interrupted)
            ) {
                return retry(
                    FailureKind::Transport,
                    "Trello response was incomplete",
                    delay,
                );
            }
            let (branch, kind) = match status {
                400 => ("providerRejected", FailureKind::Validation),
                401 => ("providerRejected", FailureKind::Authentication),
                403 => ("providerRejected", FailureKind::Authorization),
                404 => ("notFound", FailureKind::NotFound),
                411 | 413..=415 | 422 => ("providerRejected", FailureKind::ProviderRejection),
                _ => {
                    return retry(
                        FailureKind::Availability,
                        "Trello update outcome is unknown",
                        delay,
                    );
                }
            };
            let receipt = exchange.receipt(&output.card_id);
            return MutationAttempt::branch(
                branch,
                output,
                receipt,
                Some(failure(kind, "Trello rejected the update")),
            );
        }
        match exchange.document {
            Err(BodyError::TooLarge) => {
                return retry(
                    FailureKind::ResponseTooLarge,
                    "Trello update response exceeded the configured limit",
                    0.0,
                );
            }
            Err(BodyError::ReflectedCredential) => {
                return retry(
                    FailureKind::Protocol,
                    "Trello update response reflected credentials",
                    0.0,
                );
            }
            _ => {}
        }
        let (card, receipt) = match read() {
            Ok(result) => result,
            Err(error) => return read_failure(error, output, true),
        };
        if !update.matches(&card) {
            return retry(
                FailureKind::Protocol,
                "Trello did not confirm the requested card changes",
                0.0,
            );
        }
        output.card = Some(card);
        MutationAttempt::branch("updated", output, receipt, None)
    }
}

struct CardUpdate {
    fields: Map<String, Value>,
    label_ids: Option<Vec<String>>,
    member_ids: Option<Vec<String>>,
    add_label_ids: Vec<String>,
    remove_label_ids: Vec<String>,
}

impl CardUpdate {
    fn new(input: &UpdateCardInput) -> Result<Self, &'static str> {
        let list = input.list_id.trim();
        let board = input.board_id.trim();
        if !valid_id(input.card_id.trim())
            || (!list.is_empty() && !valid_id(list))
            || (!board.is_empty() && (list.is_empty() || !valid_id(board)))
        {
            return Err("Use valid card, list, and board IDs. A board requires a list");
        }
        let mut fields = Map::new();
        for (field, id) in [("idList", list), ("idBoard", board)] {
            if !id.is_empty() {
                fields.insert(field.into(), json!(id));
            }
        }
        if let Some(position) = position_value(&input.position)? {
            fields.insert("pos".into(), position);
        }
        for (field, value) in [
            ("closed", input.is_closed),
            ("dueComplete", input.is_due_complete),
        ] {
            if let Some(value) = value {
                fields.insert(field.into(), json!(value));
            }
        }
        match (input.due.as_deref(), input.should_clear_due) {
            (Some(_), true) => return Err("Set either due or shouldClearDue"),
            (Some(value), false) => {
                let date = parse_time(value).ok_or("Due must be an RFC 3339 timestamp")?;
                fields.insert(
                    "due".into(),
                    json!(date.to_rfc3339_opts(SecondsFormat::Millis, true)),
                );
            }
            (None, true) => {
                fields.insert("due".into(), Value::Null);
            }
            (None, false) => {}
        }
        let label_ids = input.label_ids.as_deref().map(validated_ids).transpose()?;
        let member_ids = input.member_ids.as_deref().map(validated_ids).transpose()?;
        let add_label_ids = validated_ids(&input.add_label_ids)?;
        let remove_label_ids = validated_ids(&input.remove_label_ids)?;
        if add_label_ids
            .iter()
            .any(|id| contains_id(&remove_label_ids, id))
            || (label_ids.is_some() && !(add_label_ids.is_empty() && remove_label_ids.is_empty()))
        {
            return Err("A label change cannot overlap another change to the same label");
        }
        for (field, ids) in [("idLabels", &label_ids), ("idMembers", &member_ids)] {
            if let Some(ids) = ids {
                fields.insert(field.into(), json!(ids.join(",")));
            }
        }
        let update = Self {
            fields,
            label_ids,
            member_ids,
            add_label_ids,
            remove_label_ids,
        };
        if update.fields.is_empty() && !update.has_label_changes() {
            return Err("Set at least one card change");
        }
        Ok(update)
    }

    fn has_label_changes(&self) -> bool {
        !self.add_label_ids.is_empty() || !self.remove_label_ids.is_empty()
    }

    fn resolve_label_changes(&mut self, current: Card) -> Result<(), &'static str> {
        if current.has_more_labels {
            return Err("Replace the full label list when the card has more than 50 labels");
        }
        let mut ids = current.label_ids;
        ids.retain(|id| !contains_id(&self.remove_label_ids, id));
        for id in &self.add_label_ids {
            if !contains_id(&ids, id) {
                ids.push(id.clone());
            }
        }
        if ids.len() > 50 {
            return Err("A card may carry up to 50 labels");
        }
        self.fields.insert("idLabels".into(), json!(ids.join(",")));
        self.label_ids = Some(ids);
        Ok(())
    }

    fn matches(&self, card: &Card) -> bool {
        let milliseconds = |text: &str| parse_time(text).map(|date| date.timestamp_millis());
        for (field, actual) in [("idList", &card.list_id), ("idBoard", &card.board_id)] {
            if self
                .fields
                .get(field)
                .and_then(Value::as_str)
                .is_some_and(|expected| !actual.eq_ignore_ascii_case(expected))
            {
                return false;
            }
        }
        for (field, actual) in [
            ("closed", card.is_closed),
            ("dueComplete", card.is_due_complete),
        ] {
            if self
                .fields
                .get(field)
                .and_then(Value::as_bool)
                .is_some_and(|expected| actual != expected)
            {
                return false;
            }
        }
        if let Some(due) = self.fields.get("due")
            && due.as_str().and_then(milliseconds) != card.due.as_deref().and_then(milliseconds)
        {
            return false;
        }
        self.label_ids
            .as_ref()
            .is_none_or(|ids| !card.has_more_labels && matches_ids(ids, &card.label_ids))
            && self
                .member_ids
                .as_ref()
                .is_none_or(|ids| matches_ids(ids, &card.member_ids))
    }
}

fn contains_id(ids: &[String], wanted: &str) -> bool {
    ids.iter().any(|id| id.eq_ignore_ascii_case(wanted))
}

fn matches_ids(first: &[String], second: &[String]) -> bool {
    first.len() == second.len() && first.iter().all(|id| contains_id(second, id))
}

fn read_failure(
    error: ReadError,
    output: UpdateCardOutput,
    after_write: bool,
) -> MutationAttempt<UpdateCardOutput> {
    match error {
        ReadError::Retry(kind, message, delay) => retry(kind, message, delay),
        ReadError::Branch(branch, kind, message) if after_write || branch == "invalidResponse" => {
            retry(kind, message, 0.0)
        }
        ReadError::Branch(branch, kind, message) => MutationAttempt::branch(
            branch,
            output,
            Receipt::default(),
            Some(failure(kind, message)),
        ),
    }
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> MutationAttempt<UpdateCardOutput> {
    MutationAttempt::retry(failure(kind, message), delay)
}

fn failure(kind: FailureKind, message: &str) -> Failure {
    Failure::new(kind, "trello", OPERATION, message)
}
