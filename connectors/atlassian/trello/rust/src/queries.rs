// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::cards::{SUMMARY_FIELDS, decode_card, parse_time, valid_id};
use crate::client::ReadError;
use crate::generated_definitions::{GetCard, ListCards};
use crate::{Card, Client};
use chrono::{DateTime, Utc};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::sync::Arc;
use url::form_urlencoded::Serializer;

/// Identifies one card for a detail read.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetCardInput {
    /// Trello card ID of 24 hexadecimal characters.
    pub card_id: String,
}

/// Selects one page of cards on a board or a list.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListCardsInput {
    /// Board ID. Set exactly one of board_id and list_id.
    pub board_id: String,
    /// List ID. Set exactly one of board_id and list_id.
    pub list_id: String,
    /// Archive filter: open, closed, or all. Empty defaults to open.
    pub status: String,
    /// Keep cards due strictly before this RFC 3339 time.
    pub due_before: Option<String>,
    /// Keep cards due at or after this RFC 3339 time.
    pub due_after: Option<String>,
    /// When set, filters by whether the card has a due date.
    pub has_due_date: Option<bool>,
    /// When set, filters by whether the card is marked complete.
    pub is_due_complete: Option<bool>,
    /// Number of cards to scan from 1 through 100. Zero defaults to 50.
    pub page_size: i64,
    /// Cursor returned as next_before. Empty begins with the newest cards.
    pub before: String,
}

/// Returned cards and continuation position, before and after due-date filtering.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListCardsOutput {
    /// Matching cards, in provider order.
    pub cards: Vec<Card>,
    /// Count scanned before filters were applied.
    pub scanned_card_count: usize,
    /// Cursor for the next page. Empty means the last page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_before: String,
}

/// Reads one card with its description, members and workflow list.
pub struct GetCardOperation(Arc<Client>);
/// Reads one page of filtered card summaries.
pub struct ListCardsOperation(Arc<Client>);

impl Client {
    /// Bind the detail lookup to this Trello connection.
    pub fn get_card(self: &Arc<Self>) -> GetCardOperation {
        GetCardOperation(self.clone())
    }

    /// Bind the paginated card query to this Trello connection.
    pub fn list_cards(self: &Arc<Self>) -> ListCardsOperation {
        ListCardsOperation(self.clone())
    }
}

/// Bind getCard to a Dex Step with application branch targets.
pub fn new_get_card_step<Input>(
    config: QueryStepConfig<Input, GetCardOperation>,
) -> Result<QueryStep<Input, GetCardOperation>, ValidationError> {
    if config.connection.provider != "trello" {
        return Err(ValidationError::new(
            "The connection provider is not Trello",
        ));
    }
    QueryStep::new(config)
}

/// Bind listCards to a Dex Step with application branch targets.
pub fn new_list_cards_step<Input>(
    config: QueryStepConfig<Input, ListCardsOperation>,
) -> Result<QueryStep<Input, ListCardsOperation>, ValidationError> {
    if config.connection.provider != "trello" {
        return Err(ValidationError::new(
            "The connection provider is not Trello",
        ));
    }
    QueryStep::new(config)
}

impl Query for GetCardOperation {
    type Input = GetCardInput;
    type Output = Card;

    fn definition(&self) -> QueryDefinition {
        GetCard::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Card> {
        const OPERATION: &str = "getCard";
        let id = input.card_id.trim();
        if !valid_id(id) {
            return validation_attempt(OPERATION, "cardId must be a 24-character Trello ID");
        }
        let reply = match self.0.get(call, &card_detail_path(id)) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, Receipt::default()),
        };
        let receipt = reply.receipt(id);
        match decode_card(reply.document, true).filter(|card| card.id.eq_ignore_ascii_case(id)) {
            Some(card) => QueryAttempt::branch("found", card, receipt, None),
            None => ReadError::malformed().attempt(OPERATION, receipt),
        }
    }
}

impl Query for ListCardsOperation {
    type Input = ListCardsInput;
    type Output = ListCardsOutput;

    fn definition(&self) -> QueryDefinition {
        ListCards::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<ListCardsOutput> {
        const OPERATION: &str = "listCards";
        let request = match ListRequest::new(input) {
            Ok(request) => request,
            Err(message) => return validation_attempt(OPERATION, message),
        };
        let reply = match self.0.get(call, &request.path) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, Receipt::default()),
        };
        let receipt = reply.receipt("");
        match request.decode(reply.document) {
            Some(page) => QueryAttempt::branch("listed", page, receipt, None),
            None => ReadError::malformed().attempt(OPERATION, receipt),
        }
    }
}

pub(crate) fn card_detail_path(id: &str) -> String {
    let query = Serializer::new(String::new())
        .append_pair("fields", &format!("{SUMMARY_FIELDS},desc"))
        .append_pair("members", "true")
        .append_pair("member_fields", "fullName,username")
        .append_pair("list", "true")
        .finish();
    format!("/cards/{id}?{query}")
}

struct ListRequest {
    path: String,
    size: usize,
    filters: DueFilters,
}

impl ListRequest {
    fn new(input: &ListCardsInput) -> Result<Self, &'static str> {
        let board = input.board_id.trim();
        let list = input.list_id.trim();
        let source = match (board, list) {
            (id, "") if valid_id(id) => format!("/boards/{id}/cards"),
            ("", id) if valid_id(id) => format!("/lists/{id}/cards"),
            _ => return Err("Set one valid boardId or listId"),
        };
        let status = match input.status.as_str() {
            "" => "open",
            status @ ("open" | "closed" | "all") => status,
            _ => return Err("status must be open, closed, or all"),
        };
        let size = match input.page_size {
            0 => 50,
            size @ 1..=100 => size as usize,
            _ => return Err("pageSize must be 0 through 100"),
        };
        let filters = DueFilters::new(input)?;
        let mut query = Serializer::new(String::new());
        query
            .append_pair("filter", status)
            .append_pair("fields", SUMMARY_FIELDS)
            .append_pair("limit", &size.to_string())
            .append_pair("sort", "-id");
        let cursor = input.before.trim();
        if !cursor.is_empty() {
            if !valid_id(cursor) {
                return Err("before must be a Trello card ID");
            }
            query.append_pair("before", cursor);
        }
        Ok(Self {
            path: format!("{source}?{}", query.finish()),
            size,
            filters,
        })
    }

    fn decode(&self, json: Value) -> Option<ListCardsOutput> {
        let Value::Array(rows) = json else {
            return None;
        };
        if rows.len() > self.size {
            return None;
        }
        let count = rows.len();
        let cards = rows
            .into_iter()
            .map(|row| decode_card(row, false))
            .collect::<Option<Vec<_>>>()?;
        let next_before = if count == self.size {
            cards
                .iter()
                .min_by_key(|card| card.id.to_ascii_lowercase())
                .map(|card| card.id.clone())
                .unwrap_or_default()
        } else {
            String::new()
        };
        let cards = cards
            .into_iter()
            .filter(|card| self.filters.matches(card))
            .collect();
        Some(ListCardsOutput {
            cards,
            scanned_card_count: count,
            next_before,
        })
    }
}

struct DueFilters {
    before: Option<DateTime<Utc>>,
    after: Option<DateTime<Utc>>,
    has_due_date: Option<bool>,
    is_due_complete: Option<bool>,
}

impl DueFilters {
    fn new(input: &ListCardsInput) -> Result<Self, &'static str> {
        let parse = |text: Option<&str>| {
            text.map(|text| parse_time(text).ok_or("Due filter requires an RFC 3339 time"))
                .transpose()
        };
        let before = parse(input.due_before.as_deref())?;
        let after = parse(input.due_after.as_deref())?;
        if (before.is_some() || after.is_some()) && input.has_due_date == Some(false) {
            return Err("Due range requires a due date");
        }
        if after
            .zip(before)
            .is_some_and(|(after, before)| after >= before)
        {
            return Err("dueAfter must be earlier than dueBefore");
        }
        Ok(Self {
            before,
            after,
            has_due_date: input.has_due_date,
            is_due_complete: input.is_due_complete,
        })
    }

    fn matches(&self, card: &Card) -> bool {
        if self
            .has_due_date
            .is_some_and(|required| card.due.is_some() != required)
            || self
                .is_due_complete
                .is_some_and(|required| card.is_due_complete != required)
        {
            return false;
        }
        let due = card.due.as_deref().and_then(parse_time);
        self.before
            .is_none_or(|bound| due.is_some_and(|due| due < bound))
            && self
                .after
                .is_none_or(|bound| due.is_some_and(|due| due >= bound))
    }
}

fn validation_attempt<T: Default>(operation: &str, message: &'static str) -> QueryAttempt<T> {
    ReadError::Branch("defect", FailureKind::Validation, message)
        .attempt(operation, Receipt::default())
}
