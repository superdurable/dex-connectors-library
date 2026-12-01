// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Client;
use crate::cards::{optional_time, parse_time, valid_id};
use crate::dispatch::LimitedWrite;
use crate::generated_definitions::{AddComment, CreateCard};
use chrono::SecondsFormat;
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{collections::HashSet, sync::Arc};

/// Card contents and destination for a new Trello card.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateCardInput {
    /// 24-character ID of the destination list.
    pub list_id: String,
    /// One-line card name, up to 16,384 characters.
    pub name: String,
    /// Plain-text description. Blank omits it.
    pub description: String,
    /// Optional RFC 3339 due timestamp.
    pub due: Option<String>,
    /// Up to 50 labels from the destination board.
    pub label_ids: Vec<String>,
    /// Up to 50 members from the destination board.
    pub member_ids: Vec<String>,
    /// Top, bottom, or a positive number. Blank uses Trello's default.
    pub position: String,
}

/// Created card reference and the requested name and list.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateCardOutput {
    /// New card ID, blank when unavailable.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub card_id: String,
    /// Requested name.
    pub name: String,
    /// Requested list ID.
    pub list_id: String,
    /// Board ID, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub board_id: String,
    /// Eight-character link code, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub short_link: String,
    /// Card URL, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// Short card URL, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub short_url: String,
}

/// Comment contents and destination.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentInput {
    /// 24-character ID of the target card.
    pub card_id: String,
    /// Plain-text comment, up to 16,384 characters. Line breaks are preserved.
    pub text: String,
}

/// Added comment reference and its target card ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AddCommentOutput {
    /// Requested card ID.
    pub card_id: String,
    /// Comment action ID, blank when unavailable.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub comment_id: String,
    /// Author's board member ID, when supplied.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub author_member_id: String,
    /// RFC 3339 timestamp, when supplied and valid.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub created_at: Option<String>,
}

/// Creates a card with the configured limited resend policy.
pub struct CreateCardOperation(Arc<Client>);

/// Adds a comment with the configured limited resend policy.
pub struct AddCommentOperation(Arc<Client>);

impl Client {
    /// Bind the createCard operation.
    pub fn create_card(self: &Arc<Self>) -> CreateCardOperation {
        CreateCardOperation(self.clone())
    }

    /// Bind the addComment operation.
    pub fn add_comment(self: &Arc<Self>) -> AddCommentOperation {
        AddCommentOperation(self.clone())
    }
}

/// Bind createCard to a Trello connection and declared Step branches.
pub fn new_create_card_step<Input>(
    config: MutationStepConfig<Input, CreateCardOperation>,
) -> Result<MutationStep<Input, CreateCardOperation>, ValidationError> {
    if config.connection.provider != "trello" {
        return Err(ValidationError::new("Trello connection provider differs"));
    }
    MutationStep::new(config)
}

/// Bind addComment to a Trello connection and declared Step branches.
pub fn new_add_comment_step<Input>(
    config: MutationStepConfig<Input, AddCommentOperation>,
) -> Result<MutationStep<Input, AddCommentOperation>, ValidationError> {
    if config.connection.provider != "trello" {
        return Err(ValidationError::new("Trello connection provider differs"));
    }
    MutationStep::new(config)
}

impl Mutation for CreateCardOperation {
    type Input = CreateCardInput;
    type Output = CreateCardOutput;

    fn definition(&self) -> MutationDefinition {
        CreateCard::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        const OPERATION: &str = "createCard";
        let echo = CreateCardOutput {
            list_id: input.list_id.trim().into(),
            name: input.name.trim().into(),
            ..CreateCardOutput::default()
        };
        let body = match create_card_body(input, &echo) {
            Ok(body) => body,
            Err(message) => return validation_failure(OPERATION, echo, message),
        };
        LimitedWrite {
            operation: OPERATION,
            success_branch: "created",
            not_found_branch: "providerRejected",
            timeout: self.definition().step_defaults.execute_method_timeout,
            path: "/cards",
            body: &body,
            object_id: "",
        }
        .execute(&self.0, call, echo.clone(), |document| {
            let fields: CreatedCard = Deserialize::deserialize(document).ok()?;
            let id = valid_document_id(document)?;
            let output = CreateCardOutput {
                card_id: id.into(),
                board_id: trello_id(&fields.id_board),
                short_link: fields
                    .short_link
                    .filter(|value| {
                        value.len() == 8 && value.bytes().all(|byte| byte.is_ascii_alphanumeric())
                    })
                    .unwrap_or_default(),
                url: fields.url.unwrap_or_default(),
                short_url: fields.short_url.unwrap_or_default(),
                ..echo
            };
            Some((output, id))
        })
    }
}

impl Mutation for AddCommentOperation {
    type Input = AddCommentInput;
    type Output = AddCommentOutput;

    fn definition(&self) -> MutationDefinition {
        AddComment::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        const OPERATION: &str = "addComment";
        let card_id = input.card_id.trim();
        let echo = AddCommentOutput {
            card_id: card_id.into(),
            ..AddCommentOutput::default()
        };
        if !valid_id(card_id) || !has_valid_text(&input.text, true) {
            return validation_failure(
                OPERATION,
                echo,
                "A valid card ID and plain-text comment are required",
            );
        }
        let body = json!({"text": &input.text}).to_string();
        LimitedWrite {
            operation: OPERATION,
            success_branch: "added",
            not_found_branch: "notFound",
            timeout: self.definition().step_defaults.execute_method_timeout,
            path: &format!("/cards/{card_id}/actions/comments"),
            body: body.as_bytes(),
            object_id: card_id,
        }
        .execute(&self.0, call, echo.clone(), |document| {
            let fields: CommentAction = Deserialize::deserialize(document).ok()?;
            let id = valid_document_id(document)?;
            let output = AddCommentOutput {
                comment_id: id.into(),
                author_member_id: trello_id(&fields.id_member_creator),
                created_at: optional_time(fields.date.as_deref()).flatten(),
                ..echo
            };
            Some((output, id))
        })
    }
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct CreatedCard {
    id_board: Option<String>,
    short_link: Option<String>,
    url: Option<String>,
    short_url: Option<String>,
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct CommentAction {
    id_member_creator: Option<String>,
    date: Option<String>,
}

fn create_card_body(
    input: &CreateCardInput,
    echo: &CreateCardOutput,
) -> Result<Vec<u8>, &'static str> {
    if !valid_id(&echo.list_id)
        || echo.name.is_empty()
        || echo.name.chars().count() > 16_384
        || echo.name.bytes().any(|byte| byte < b' ' || byte == 0x7f)
        || !has_valid_text(&input.description, false)
    {
        return Err(
            "A valid destination list, one-line name, and plain-text description are required",
        );
    }
    let mut payload = json!({"idList": &echo.list_id, "name": &echo.name});
    if !input.description.trim().is_empty() {
        payload["desc"] = json!(input.description);
    }
    if let Some(due) = input.due.as_deref() {
        let due = parse_time(due).ok_or("Due must be an RFC 3339 timestamp")?;
        payload["due"] = json!(due.to_rfc3339_opts(SecondsFormat::Millis, true));
    }
    for (field, ids) in [
        ("idLabels", &input.label_ids),
        ("idMembers", &input.member_ids),
    ] {
        if !ids.is_empty() {
            payload[field] = json!(validated_ids(ids)?.join(","));
        }
    }
    if let Some(position) = position_value(&input.position)? {
        payload["pos"] = position;
    }
    Ok(payload.to_string().into_bytes())
}

pub(crate) fn validated_ids(ids: &[String]) -> Result<Vec<String>, &'static str> {
    let ids = ids
        .iter()
        .map(|id| id.trim().to_owned())
        .collect::<Vec<_>>();
    let mut seen = HashSet::new();
    if ids.len() > 50
        || ids
            .iter()
            .any(|id| !valid_id(id) || !seen.insert(id.to_ascii_lowercase()))
    {
        return Err("Label and member lists accept up to 50 distinct Trello IDs");
    }
    Ok(ids)
}

pub(crate) fn position_value(position: &str) -> Result<Option<Value>, &'static str> {
    match position.trim() {
        "" => Ok(None),
        value @ ("top" | "bottom") => Ok(Some(json!(value))),
        value => {
            let position = value
                .parse::<f64>()
                .ok()
                .filter(|number| number.is_finite() && *number > 0.0)
                .ok_or("Position must be top, bottom, or a positive number")?;
            if position.fract() == 0.0 && position <= (1u64 << 53) as f64 {
                Ok(Some(json!(position as u64)))
            } else {
                Ok(Some(json!(position)))
            }
        }
    }
}

fn valid_document_id(document: &Value) -> Option<&str> {
    document.get("id")?.as_str().filter(|id| valid_id(id))
}

fn trello_id(value: &Option<String>) -> String {
    value
        .as_deref()
        .filter(|id| valid_id(id))
        .unwrap_or_default()
        .into()
}

fn has_valid_text(text: &str, required: bool) -> bool {
    (!required || !text.trim().is_empty())
        && text.chars().count() <= 16_384
        && !text
            .bytes()
            .any(|byte| (byte < b' ' && !matches!(byte, b'\r' | b'\n' | b'\t')) || byte == 0x7f)
}

pub(crate) fn validation_failure<Output>(
    operation: &str,
    echo: Output,
    message: &str,
) -> MutationAttempt<Output> {
    MutationAttempt::branch(
        "defect",
        echo,
        Receipt::default(),
        Some(Failure::new(
            FailureKind::Validation,
            "trello",
            operation,
            message,
        )),
    )
}
