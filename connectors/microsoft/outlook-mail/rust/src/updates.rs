// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions, requests, results,
    transport::{Outcome, PROVIDER, Response, Session, failure},
};
use dex_connectors_sdk::{
    Call, CallId, FailureKind, IdempotencyKey, Mutation, MutationAttempt, MutationDefinition,
    MutationStep, MutationStepConfig, Receipt, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json};
use std::{collections::HashSet, sync::Arc};

const MOVE: &str = "moveMessage";
const SET_FLAGS: &str = "setMessageFlags";

/// Move one message to an existing folder in the same mailbox.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MoveMessageInput {
    /// Immutable message ID from an earlier search or read.
    pub message_id: String,
    /// Destination folder ID or well-known name such as archive.
    pub destination_folder: String,
}

/// Confirm the message's destination.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MovedMessage {
    /// Immutable message ID.
    pub message_id: String,
    /// Resolved ID of the destination folder.
    pub destination_folder_id: String,
    /// Display name returned by Graph, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub destination_folder_name: String,
    /// Whether the message was already in the destination when read.
    #[serde(skip_serializing_if = "is_false")]
    pub was_already_moved: bool,
}

/// Replace selected message properties with absolute values.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SetMessageFlagsInput {
    /// Immutable message ID from an earlier search or read.
    pub message_id: String,
    /// True marks read, false marks unread, and None preserves the current value.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_read: Option<bool>,
    /// One of notFlagged, flagged, or complete. None preserves the current value.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub flag_status: Option<String>,
    /// Replacement categories. An empty list clears them and None preserves them.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub categories: Option<Vec<String>>,
}

/// Confirm the resulting read state, follow-up flag, and categories.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MessageFlags {
    /// Immutable message ID.
    pub message_id: String,
    /// Whether the message is marked read.
    pub is_read: bool,
    /// The provider follow-up flag.
    pub flag_status: String,
    /// Resulting message categories.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub categories: Vec<String>,
    /// Whether the message already held every requested value.
    #[serde(skip_serializing_if = "is_false")]
    pub was_already_applied: bool,
}

impl Client {
    /// Bind a Mutation that reads the current folder before moving the message.
    pub fn move_message(self: &Arc<Self>) -> MoveMessageOperation {
        MoveMessageOperation(self.clone())
    }

    /// Bind a Mutation that applies only the changed read state, flag, and categories.
    pub fn set_message_flags(self: &Arc<Self>) -> SetMessageFlagsOperation {
        SetMessageFlagsOperation(self.clone())
    }
}

/// Move one Outlook Mail message through a bound client.
pub struct MoveMessageOperation(Arc<Client>);

impl Mutation for MoveMessageOperation {
    type Input = MoveMessageInput;
    type Output = MovedMessage;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::MoveMessage::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let id = input.message_id.trim();
        let Ok(destination) = requests::folder_name(&input.destination_folder, "") else {
            return invalid_input(MOVE);
        };
        if !requests::is_id(id) {
            return invalid_input(MOVE);
        }
        let mut session = match self.0.open(call) {
            Ok(session) => session,
            Err(response) => return terminal(MOVE, call, "", response),
        };
        let path = requests::message_path(id);
        let read = read_selected(&mut session, call, &path, "id,parentFolderId");
        if read.outcome != Outcome::Success {
            return terminal(MOVE, call, id, read);
        }
        let Some(message) = results::message_summary(&read.body) else {
            return malformed(MOVE);
        };
        let folder = read_selected(
            &mut session,
            call,
            &format!("/mailFolders/{destination}"),
            "id,displayName",
        );
        if folder.outcome == Outcome::MissingItem {
            return MutationAttempt::branch(
                "providerRejected",
                MovedMessage::default(),
                folder.receipt(call, id),
                Some(failure(
                    MOVE,
                    FailureKind::NotFound,
                    "The Outlook Mail destination folder does not exist",
                )),
            );
        }
        if folder.outcome != Outcome::Success {
            return terminal(MOVE, call, id, folder);
        }
        let Some(Folder {
            id: folder_id,
            display_name,
        }) = serde_json::from_slice::<Folder>(&folder.body)
            .ok()
            .filter(|folder| requests::is_id(&folder.id))
        else {
            return malformed(MOVE);
        };
        let mut moved = MovedMessage {
            message_id: message.id,
            destination_folder_id: folder_id,
            destination_folder_name: display_name.unwrap_or_default(),
            was_already_moved: false,
        };
        if message.folder_id == moved.destination_folder_id {
            moved.was_already_moved = true;
            let receipt = read.receipt(call, &moved.message_id);
            return MutationAttempt::branch("moved", moved, receipt, None);
        }
        let response = session.write(
            call,
            "POST",
            &format!("{path}/move"),
            Some(&json!({"destinationId": moved.destination_folder_id})),
        );
        if response.outcome == Outcome::MissingItem {
            return MutationAttempt::retry(
                failure(
                    MOVE,
                    FailureKind::NotFound,
                    "Outlook Mail message disappeared during the move",
                ),
                0.0,
            );
        }
        if response.outcome != Outcome::Success {
            return terminal(MOVE, call, id, response);
        }
        let Some(confirmation) = results::message_summary(&response.body) else {
            return malformed(MOVE);
        };
        moved.message_id = confirmation.id;
        let receipt = response.receipt(call, &moved.message_id);
        MutationAttempt::branch("moved", moved, receipt, None)
    }
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct Folder {
    id: String,
    display_name: Option<String>,
}

/// Apply absolute flag and category changes through a bound client.
pub struct SetMessageFlagsOperation(Arc<Client>);

impl Mutation for SetMessageFlagsOperation {
    type Input = SetMessageFlagsInput;
    type Output = MessageFlags;

    fn definition(&self) -> MutationDefinition {
        generated_definitions::SetMessageFlags::definition()
    }

    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(call_id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let id = input.message_id.trim();
        if !requests::is_id(id) || !valid_flags(input) {
            return invalid_input(SET_FLAGS);
        }
        let mut session = match self.0.open(call) {
            Ok(session) => session,
            Err(response) => return terminal(SET_FLAGS, call, "", response),
        };
        let path = requests::message_path(id);
        let read = read_selected(&mut session, call, &path, "id,isRead,flag,categories");
        if read.outcome != Outcome::Success {
            return terminal(SET_FLAGS, call, id, read);
        }
        let Some((current, all_categories)) = results::message_state(&read.body) else {
            return malformed(SET_FLAGS);
        };
        let mut changes = Map::new();
        let is_read = input.is_read.unwrap_or(current.is_read);
        if is_read != current.is_read {
            changes.insert("isRead".into(), json!(is_read));
        }
        let flag_status = if let Some(status) = &input.flag_status
            && *status != current.flag_status
        {
            changes.insert("flag".into(), json!({"flagStatus": status}));
            status.clone()
        } else {
            current.flag_status
        };
        let categories = if let Some(requested) = &input.categories
            && !same_categories(requested, &all_categories)
        {
            changes.insert("categories".into(), json!(requested));
            requested.clone()
        } else {
            current.categories
        };
        let flags = MessageFlags {
            message_id: current.id,
            is_read,
            flag_status,
            categories,
            was_already_applied: changes.is_empty(),
        };
        if flags.was_already_applied {
            let receipt = read.receipt(call, &flags.message_id);
            return MutationAttempt::branch("updated", flags, receipt, None);
        }
        let updated = session.write(call, "PATCH", &path, Some(&Value::Object(changes)));
        if updated.outcome != Outcome::Success {
            return terminal(SET_FLAGS, call, &flags.message_id, updated);
        }
        let receipt = updated.receipt(call, &flags.message_id);
        MutationAttempt::branch("updated", flags, receipt, None)
    }
}

/// Build a move Step bound to a Microsoft Outlook Mail connection.
pub fn new_move_message_step<I>(
    config: MutationStepConfig<I, MoveMessageOperation>,
) -> Result<MutationStep<I, MoveMessageOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new(
            "Outlook Mail connection provider differs",
        ));
    }
    MutationStep::new(config)
}

/// Build an absolute state update Step bound to a Microsoft Outlook Mail connection.
pub fn new_set_message_flags_step<I>(
    config: MutationStepConfig<I, SetMessageFlagsOperation>,
) -> Result<MutationStep<I, SetMessageFlagsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new(
            "Outlook Mail connection provider differs",
        ));
    }
    MutationStep::new(config)
}

fn valid_flags(input: &SetMessageFlagsInput) -> bool {
    if input.is_read.is_none() && input.flag_status.is_none() && input.categories.is_none() {
        return false;
    }
    if input
        .flag_status
        .as_deref()
        .is_some_and(|status| !matches!(status, "notFlagged" | "flagged" | "complete"))
    {
        return false;
    }
    let Some(categories) = &input.categories else {
        return true;
    };
    let mut names = HashSet::new();
    categories.len() <= 25
        && categories.iter().all(|name| {
            !name.is_empty()
                && name == name.trim()
                && name.chars().count() <= 255
                && !name
                    .chars()
                    .any(|character| character < ' ' || character == '\u{7f}')
                && names.insert(lowercase(name))
        })
}

fn same_categories(requested: &[String], current: &[String]) -> bool {
    if requested.len() != current.len() {
        return false;
    }
    let existing = current
        .iter()
        .map(|name| lowercase(name))
        .collect::<HashSet<_>>();
    requested
        .iter()
        .all(|name| existing.contains(&lowercase(name)))
}

fn lowercase(name: &str) -> String {
    name.chars()
        .map(|character| {
            character
                .to_lowercase()
                .next()
                .expect("lowercase character")
        })
        .collect()
}

fn read_selected(
    session: &mut Session<'_>,
    call: &Call<'_>,
    path: &str,
    properties: &str,
) -> Response {
    session.get(
        call,
        &requests::with_query(path, &[("$select", properties)]),
        false,
        false,
    )
}

fn terminal<O: Default>(
    operation: &str,
    call: &Call<'_>,
    id: &str,
    response: Response,
) -> MutationAttempt<O> {
    let problem = failure(
        operation,
        response.failure.expect("non-successful Graph response"),
        "Microsoft Graph could not confirm the mailbox change",
    );
    if matches!(
        response.outcome,
        Outcome::Retry | Outcome::Invalid | Outcome::Ambiguous
    ) || response.status != 0 && !is_definite_refusal(response.status)
    {
        return MutationAttempt::retry(problem, response.retry_after);
    }
    let branch = match response.outcome {
        Outcome::MissingItem => "notFound",
        Outcome::Defect => "defect",
        _ => "providerRejected",
    };
    MutationAttempt::branch(
        branch,
        O::default(),
        response.receipt(call, id),
        Some(problem),
    )
}

pub(crate) fn is_definite_refusal(status: u16) -> bool {
    matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422)
}

fn malformed<O>(operation: &str) -> MutationAttempt<O> {
    MutationAttempt::retry(
        failure(
            operation,
            FailureKind::Protocol,
            "Microsoft Graph returned invalid mail data",
        ),
        0.0,
    )
}

fn invalid_input<O: Default>(operation: &str) -> MutationAttempt<O> {
    MutationAttempt::branch(
        "defect",
        O::default(),
        Receipt::default(),
        Some(failure(
            operation,
            FailureKind::Validation,
            "Invalid Outlook Mail change input",
        )),
    )
}

fn is_false(value: &bool) -> bool {
    !value
}
