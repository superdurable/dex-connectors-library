// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    CardChangedTrigger, Client, MemberReference,
    cards::{optional_time, parse_time, valid_id},
};
use chrono::{DateTime, SecondsFormat, TimeDelta, Utc};
use dex_connectors_sdk::{
    Call, ConnectionRef, Rfc3339NanoTimestamp, ValidationError,
    pollingtrigger::new_trigger_credential_call,
    trigger::{TriggerContext, TriggerEvent},
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::{collections::BTreeSet, sync::Arc, time::Duration};
use url::form_urlencoded::Serializer;

const PAGE_SIZE: usize = 500;
const MAXIMUM_PAGES: usize = 20;
const MAXIMUM_SEEN: usize = 2000;
const LOOKBACK: TimeDelta = TimeDelta::minutes(1);
const ACTION_FILTER: &str = "createCard,copyCard,convertToCardFromCheckItem,emailCard,updateCard,commentCard,moveCardToBoard,deleteCard";

/// Board watched by the cardChanged binding.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct CardChangedTriggerConfiguration {
    /// Trello board ID or the eight-character short link in its web URL.
    pub board_id: String,
}

impl CardChangedTriggerConfiguration {
    /// Reject an invalid board ID or short link before starting the binding.
    pub fn validate(&self) -> Result<(), ValidationError> {
        if valid_id(&self.board_id)
            || (self.board_id.len() == 8
                && self
                    .board_id
                    .bytes()
                    .all(|byte| byte.is_ascii_alphanumeric()))
        {
            return Ok(());
        }
        Err(ValidationError::new(
            "cardChanged boardId must be a Trello ID or board short link",
        ))
    }
}

/// Trello action that produced a cardChanged event.
#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub enum CardActionType {
    /// A card was created in a list.
    CreateCard,
    /// A card was copied.
    CopyCard,
    /// A checklist item became a card.
    ConvertToCardFromCheckItem,
    /// An emailed card arrived.
    EmailCard,
    /// A card field changed.
    UpdateCard,
    /// A comment was added.
    CommentCard,
    /// A card moved from another board.
    MoveCardToBoard,
    /// A card was deleted.
    DeleteCard,
}

/// Card snapshot included in an action. Use getCard to read its current state.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ActionCard {
    /// Trello card ID.
    pub id: String,
    /// Name when recorded.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Link code when recorded.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub short_link: String,
    /// Card number on its board when recorded.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub short_id: i64,
    /// List ID when recorded.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub list_id: String,
    /// Archive state when recorded.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub is_closed: Option<bool>,
}

/// List snapshot included in a Trello action.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ActionList {
    /// Trello list ID.
    pub id: String,
    /// List name when recorded.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
}

/// One card action observed in the watched board's history.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct CardChangedEvent {
    /// Board ID as recorded by Trello.
    pub board_id: String,
    /// Board name when recorded.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub board_name: String,
    /// Trello action ID.
    pub action_id: String,
    /// Trello action type.
    pub action_type: CardActionType,
    /// RFC 3339 UTC timestamp of the action.
    pub occurred_at: String,
    /// ID of the member who performed the action.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub member_creator_id: String,
    /// Public name and username when provided.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub member_creator: Option<MemberReference>,
    /// Card as recorded in the action.
    pub card: ActionCard,
    /// List as recorded in the action.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub list: Option<ActionList>,
    /// Source list for a card move.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub list_before: Option<ActionList>,
    /// Destination list for a card move.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub list_after: Option<ActionList>,
    /// Sorted changed field names for a card update.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub changed_fields: Vec<String>,
    /// Comment body for a comment action.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub comment_text: String,
}

pub(super) struct CardActionFetcher {
    pub(super) client: Arc<Client>,
    call: Call<'static>,
    board_id: String,
}

#[derive(Debug)]
pub(super) enum FetchError {
    InvalidCursor,
    RateLimited(Duration),
    Failed,
}

pub(super) struct ChangePage {
    pub(super) token: String,
    pub(super) events: Vec<TriggerEvent<CardChangedEvent>>,
    pub(super) more: bool,
}

impl CardActionFetcher {
    pub(super) fn new(
        client: Arc<Client>,
        connection: &ConnectionRef,
        configuration: CardChangedTriggerConfiguration,
    ) -> Result<Self, ValidationError> {
        configuration.validate()?;
        let call =
            new_trigger_credential_call(connection, &CardChangedTrigger::definition().trigger)?;
        Ok(Self {
            client,
            call,
            board_id: configuration.board_id,
        })
    }

    pub(super) fn fetch(
        &self,
        context: &TriggerContext,
        token: Option<&str>,
    ) -> Result<ChangePage, FetchError> {
        let Some(token) = token else {
            let recent = self.list(context, None, "")?;
            let mut position = Position {
                board_id: self.board_id.clone(),
                ..Position::default()
            };
            let newest = recent.iter().map(|action| action.0).max();
            position.advance(&recent, newest);
            return Ok(ChangePage {
                token: position.encode()?,
                events: Vec::new(),
                more: false,
            });
        };
        let mut position = Position::decode(token, &self.board_id)?;
        let watermark = parse_time(&position.watermark);
        let since = watermark.map(|date| date - LOOKBACK);
        let mut actions = self.walk(context, since)?;
        let seen: BTreeSet<_> = position
            .seen_action_ids
            .iter()
            .map(String::as_str)
            .collect();
        actions.retain(|action| {
            let id = action.1.action_id.to_ascii_lowercase();
            !seen.contains(id.as_str())
                && id > position.floor_action_id
                && since.is_none_or(|since| action.0 >= since)
        });
        actions.sort_by_cached_key(|action| (action.0, action.1.action_id.to_ascii_lowercase()));
        let more = actions.len() > PAGE_SIZE;
        actions.truncate(PAGE_SIZE);
        let newest = actions.last().map(|action| action.0);
        let next_watermark = watermark.max(newest);
        if newest.is_none() {
            position.retain_recent(&actions, next_watermark);
        } else {
            position.advance(&actions, next_watermark);
        }
        let events = actions
            .into_iter()
            .map(Action::into_event)
            .collect::<Result<_, _>>()?;
        Ok(ChangePage {
            token: position.encode()?,
            events,
            more,
        })
    }

    fn walk(
        &self,
        context: &TriggerContext,
        since: Option<DateTime<Utc>>,
    ) -> Result<Vec<Action>, FetchError> {
        let mut before = String::new();
        let mut collected = Vec::new();
        for _ in 0..MAXIMUM_PAGES {
            let page = self.list(context, since, &before)?;
            let more = page.len() == PAGE_SIZE;
            if more {
                let oldest = page
                    .iter()
                    .min_by_key(|action| action.1.action_id.to_ascii_lowercase())
                    .expect("a full action page has an oldest action");
                if oldest.1.action_id == before {
                    return Err(FetchError::Failed);
                }
                before = oldest.1.action_id.clone();
            }
            collected.extend(page);
            if !more {
                return Ok(collected);
            }
        }
        Err(FetchError::InvalidCursor)
    }

    fn list(
        &self,
        context: &TriggerContext,
        since: Option<DateTime<Utc>>,
        before: &str,
    ) -> Result<Vec<Action>, FetchError> {
        self.client
            .poll_quota
            .wait(context)
            .map_err(|_| FetchError::Failed)?;
        let credentials = self
            .client
            .resolve(&self.call)
            .map_err(|_| FetchError::Failed)?;
        let mut query = Serializer::new(String::new());
        query
            .append_pair("filter", ACTION_FILTER)
            .append_pair("limit", "500")
            .append_pair("fields", "id,idMemberCreator,type,date,data")
            .append_pair("memberCreator", "true")
            .append_pair("memberCreator_fields", "fullName,username");
        if let Some(since) = since {
            query.append_pair("since", &format_time(since));
        }
        if !before.is_empty() {
            query.append_pair("before", before);
        }
        let path = format!("/boards/{}/actions?{}", self.board_id, query.finish());
        let response = self
            .client
            .exchange("GET", &path, &credentials, None, None)
            .map_err(|_| FetchError::Failed)?;
        match response.status {
            429 => {
                return Err(FetchError::RateLimited(if response.delay > 0.0 {
                    Duration::try_from_secs_f64(response.delay).unwrap_or(Duration::from_secs(10))
                } else {
                    Duration::from_secs(10)
                }));
            }
            400 if response.rejected_cursor => return Err(FetchError::InvalidCursor),
            200..=299 => {}
            _ => return Err(FetchError::Failed),
        }
        match response.document {
            Ok(Some(Value::Array(page))) if page.len() <= PAGE_SIZE => {
                page.into_iter().map(Action::decode).collect()
            }
            Ok(Some(Value::Null)) => Ok(Vec::new()),
            _ => Err(FetchError::Failed),
        }
    }
}

#[derive(Default, Serialize)]
#[serde(rename_all = "camelCase")]
struct Position {
    board_id: String,
    #[serde(skip_serializing_if = "String::is_empty")]
    watermark: String,
    #[serde(skip_serializing_if = "Vec::is_empty")]
    seen_action_ids: Vec<String>,
    #[serde(skip_serializing_if = "String::is_empty")]
    floor_action_id: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct PositionWire {
    boardid: Option<String>,
    watermark: Option<String>,
    seenactionids: Option<Vec<Option<String>>>,
    flooractionid: Option<String>,
}

impl Position {
    fn decode(token: &str, board_id: &str) -> Result<Self, FetchError> {
        let mut deserializer = serde_json::Deserializer::from_str(token);
        let object =
            Value::deserialize(&mut deserializer).map_err(|_| FetchError::InvalidCursor)?;
        let wire: PositionWire = serde_json::from_value(lowercase_fields(object))
            .map_err(|_| FetchError::InvalidCursor)?;
        if wire.boardid.as_deref() != Some(board_id) {
            return Err(FetchError::InvalidCursor);
        }
        let position = Self {
            board_id: board_id.into(),
            watermark: wire.watermark.unwrap_or_default(),
            seen_action_ids: wire
                .seenactionids
                .unwrap_or_default()
                .into_iter()
                .map(Option::unwrap_or_default)
                .collect(),
            floor_action_id: wire.flooractionid.unwrap_or_default(),
        };
        if (!position.watermark.is_empty() && parse_time(&position.watermark).is_none())
            || position
                .seen_action_ids
                .iter()
                .chain([&position.floor_action_id])
                .any(|id| {
                    !id.is_empty()
                        && (!valid_id(id) || id.bytes().any(|byte| byte.is_ascii_uppercase()))
                })
        {
            return Err(FetchError::InvalidCursor);
        }
        Ok(position)
    }

    fn encode(&self) -> Result<String, FetchError> {
        serde_json::to_string(self).map_err(|_| FetchError::Failed)
    }

    fn advance(&mut self, actions: &[Action], watermark: Option<DateTime<Utc>>) {
        if let Some(watermark) = watermark {
            self.watermark = format_time(watermark);
        }
        self.retain_recent(actions, watermark);
    }

    fn retain_recent(&mut self, actions: &[Action], watermark: Option<DateTime<Utc>>) {
        let mut ids: BTreeSet<String> = self.seen_action_ids.drain(..).collect();
        ids.extend(
            actions
                .iter()
                .map(|action| action.1.action_id.to_ascii_lowercase()),
        );
        let horizon = watermark.map(|watermark| watermark - LOOKBACK - TimeDelta::seconds(1));
        let within_window = |id: &str| {
            object_id_seconds(id)
                .and_then(DateTime::from_timestamp_secs)
                .is_some_and(|created| horizon.is_none_or(|horizon| created >= horizon))
        };
        ids.retain(|id| within_window(id));
        while ids.len() > MAXIMUM_SEEN {
            let dropped = ids.pop_first().expect("action ID limit exceeded");
            if dropped > self.floor_action_id {
                self.floor_action_id = dropped;
            }
        }
        if !within_window(&self.floor_action_id) {
            self.floor_action_id.clear();
        }
        self.seen_action_ids.extend(ids);
    }
}

struct Action(DateTime<Utc>, CardChangedEvent);

#[derive(Deserialize)]
struct ActionWire {
    id: String,
    #[serde(rename = "type")]
    action_type: CardActionType,
    date: String,
    data: Value,
    idmembercreator: Option<String>,
    membercreator: Option<Value>,
}

#[derive(Deserialize)]
struct ActionData {
    card: Value,
    list: Option<Value>,
    listbefore: Option<Value>,
    listafter: Option<Value>,
    board: Option<Value>,
    old: Option<Map<String, Value>>,
    text: Option<String>,
}

#[derive(Deserialize)]
struct ActionCardWire {
    id: String,
    name: Option<String>,
    shortlink: Option<String>,
    idshort: Option<i64>,
    idlist: Option<String>,
    closed: Option<bool>,
}

#[derive(Deserialize)]
struct ListWire {
    id: Option<String>,
    name: Option<String>,
}

#[derive(Deserialize)]
struct MemberWire {
    id: Option<String>,
    fullname: Option<String>,
    username: Option<String>,
}

impl Action {
    fn decode(raw: Value) -> Result<Self, FetchError> {
        let action: ActionWire = decode_fields(raw)?;
        let occurred_at = parse_time(&action.date).ok_or(FetchError::Failed)?;
        let data: ActionData = decode_fields(action.data)?;
        let card: ActionCardWire = decode_fields(data.card)?;
        if !valid_id(&action.id) || !valid_id(&card.id) {
            return Err(FetchError::Failed);
        }
        let board: Option<ListWire> = data.board.map(decode_fields).transpose()?;
        let (board_id, board_name) = board
            .map(|board| (board.id.unwrap_or_default(), board.name.unwrap_or_default()))
            .unwrap_or_default();
        let member: Option<MemberWire> = action.membercreator.map(decode_fields).transpose()?;
        let member_creator = member.and_then(|member| {
            let id = member.id.filter(|id| !id.is_empty())?;
            Some(MemberReference {
                id,
                full_name: member.fullname.unwrap_or_default(),
                username: member.username.unwrap_or_default(),
            })
        });
        let occurred_at_text = optional_time(Some(&action.date))
            .flatten()
            .ok_or(FetchError::Failed)?;
        Ok(Self(
            occurred_at,
            CardChangedEvent {
                board_id,
                board_name,
                action_id: action.id,
                action_type: action.action_type,
                occurred_at: occurred_at_text,
                member_creator_id: action.idmembercreator.unwrap_or_default(),
                member_creator,
                card: ActionCard {
                    id: card.id,
                    name: card.name.unwrap_or_default(),
                    short_link: card.shortlink.unwrap_or_default(),
                    short_id: card.idshort.unwrap_or_default(),
                    list_id: card.idlist.unwrap_or_default(),
                    is_closed: card.closed,
                },
                list: action_list(data.list)?,
                list_before: action_list(data.listbefore)?,
                list_after: action_list(data.listafter)?,
                changed_fields: if action.action_type == CardActionType::UpdateCard {
                    let mut fields = data
                        .old
                        .unwrap_or_default()
                        .into_iter()
                        .map(|(key, _)| key)
                        .collect::<Vec<_>>();
                    fields.sort_unstable();
                    fields
                } else {
                    Vec::new()
                },
                comment_text: if action.action_type == CardActionType::CommentCard {
                    data.text.unwrap_or_default()
                } else {
                    String::new()
                },
            },
        ))
    }

    fn into_event(self) -> Result<TriggerEvent<CardChangedEvent>, FetchError> {
        Ok(TriggerEvent {
            id: format!("trello-action-{}", self.1.action_id.to_ascii_lowercase()),
            occurred_at: Rfc3339NanoTimestamp::from_wire(&self.1.occurred_at)
                .map_err(|_| FetchError::Failed)?,
            payload: self.1,
        })
    }
}

fn action_list(raw: Option<Value>) -> Result<Option<ActionList>, FetchError> {
    let list: Option<ListWire> = raw.map(decode_fields).transpose()?;
    Ok(list.and_then(|list| {
        let id = list.id.filter(|id| !id.is_empty())?;
        Some(ActionList {
            id,
            name: list.name.unwrap_or_default(),
        })
    }))
}

fn decode_fields<T: serde::de::DeserializeOwned>(value: Value) -> Result<T, FetchError> {
    let Value::Object(_) = value else {
        return Err(FetchError::Failed);
    };
    serde_json::from_value(lowercase_fields(value)).map_err(|_| FetchError::Failed)
}

fn lowercase_fields(value: Value) -> Value {
    match value {
        Value::Object(fields) => Value::Object(
            fields
                .into_iter()
                .map(|(key, value)| (key.to_ascii_lowercase(), value))
                .collect(),
        ),
        other => other,
    }
}

fn object_id_seconds(id: &str) -> Option<i64> {
    if !valid_id(id) {
        return None;
    }
    i64::from_str_radix(id.get(..8)?, 16).ok()
}

fn format_time(date: DateTime<Utc>) -> String {
    date.to_rfc3339_opts(SecondsFormat::Millis, true)
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}

#[cfg(test)]
#[path = "card_actions_test.rs"]
mod tests;
