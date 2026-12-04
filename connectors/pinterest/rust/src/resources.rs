// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};
use serde_json::Value;

/// Input to the getBoard Query.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetBoardInput {
    /// Numeric Pinterest board id (1 to 32 digits).
    pub board_id: String,
}

/// Input to the getPin Query.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPinInput {
    /// Numeric Pinterest pin id (1 to 32 digits).
    pub pin_id: String,
}

/// Input to the listBoards Query.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBoardsInput {
    /// Maximum entries, from 1 to 250. Zero selects 25.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Opaque cursor from a previous response. Blank starts the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub bookmark: String,
}

/// Input to the listBoardPins Query.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBoardPinsInput {
    /// Numeric Pinterest board id (1 to 32 digits).
    pub board_id: String,
    /// Maximum entries, from 1 to 250. Zero selects 25.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Opaque cursor from a previous response. Blank starts the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub bookmark: String,
}

/// Input to the listBoardSections Query.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBoardSectionsInput {
    /// Numeric Pinterest board id (1 to 32 digits).
    pub board_id: String,
    /// Maximum entries, from 1 to 250. Zero selects 25.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Opaque cursor from a previous response. Blank starts the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub bookmark: String,
}

/// Input to the listBoardSectionPins Query.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListBoardSectionPinsInput {
    /// Numeric Pinterest board id (1 to 32 digits).
    pub board_id: String,
    /// Numeric Pinterest section id (1 to 32 digits).
    pub section_id: String,
    /// Maximum entries, from 1 to 250. Zero selects 25.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Opaque cursor from a previous response. Blank starts the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub bookmark: String,
}

/// Input to the listPins Query.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPinsInput {
    /// Maximum entries, from 1 to 250. Zero selects 25.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Opaque cursor from a previous response. Blank starts the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub bookmark: String,
}

/// Projected Pinterest Board returned by the API.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Board {
    /// Numeric provider ID.
    pub id: String,
    /// Display name assigned by the owner.
    pub name: String,
}

/// Projected Pinterest BoardSection returned by the API.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardSection {
    /// Numeric provider ID.
    pub id: String,
    /// Display name assigned by the owner.
    pub name: String,
}

/// Projected Pinterest Pin returned by the API.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Pin {
    /// Numeric provider ID.
    pub id: String,
    /// ID of the containing board.
    pub board_id: String,
    /// Display title, or blank when absent.
    pub title: String,
}

/// Projected Pinterest BoardsPage returned by the API.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardsPage {
    /// Entries in provider order.
    pub boards: Vec<Board>,
    /// Cursor for the next page. Blank indicates the last page.
    pub next_bookmark: String,
}

/// Projected Pinterest BoardSectionsPage returned by the API.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct BoardSectionsPage {
    /// Entries in provider order.
    pub sections: Vec<BoardSection>,
    /// Cursor for the next page. Blank indicates the last page.
    pub next_bookmark: String,
}

/// Projected Pinterest PinsPage returned by the API.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PinsPage {
    /// Entries in provider order.
    pub pins: Vec<Pin>,
    /// Cursor for the next page. Blank indicates the last page.
    pub next_bookmark: String,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
pub(super) fn valid_id(id: &str) -> bool {
    (1..=32).contains(&id.len()) && id.bytes().all(|c| c.is_ascii_digit())
}
fn valid_bookmark(value: &str) -> bool {
    value.len() <= 4096 && !value.contains(['\r', '\n'])
}
pub(super) fn page_path(base: String, size: i64, cursor: &str) -> Option<String> {
    if !(0..=250).contains(&size) || !valid_bookmark(cursor) {
        return None;
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if !cursor.is_empty() {
        query.append_pair("bookmark", cursor);
    }
    query.append_pair("page_size", &page_size(size).to_string());
    Some(format!("{base}?{}", query.finish()))
}
fn page_size(size: i64) -> usize {
    if size == 0 { 25 } else { size as usize }
}
fn id(document: &Value, field: &str) -> Option<String> {
    document
        .get(field)?
        .as_str()
        .filter(|id| valid_id(id))
        .map(str::to_owned)
}
pub(super) fn decode_board(document: &Value) -> Option<Board> {
    Some(Board {
        id: id(document, "id")?,
        name: document
            .get("name")?
            .as_str()
            .filter(|n| !n.is_empty())?
            .into(),
    })
}
pub(super) fn decode_pin(document: &Value) -> Option<Pin> {
    let title = match document.get("title") {
        None | Some(Value::Null) => String::new(),
        Some(v) => v.as_str()?.into(),
    };
    Some(Pin {
        id: id(document, "id")?,
        board_id: id(document, "board_id")?,
        title,
    })
}
fn page<T>(
    document: &Value,
    size: i64,
    decode: impl Fn(&Value) -> Option<T>,
) -> Option<(Vec<T>, String)> {
    let items = document.get("items")?.as_array()?;
    if items.len() > page_size(size) {
        return None;
    }
    let cursor = match document.get("bookmark") {
        None | Some(Value::Null) => "",
        Some(v) => v.as_str()?,
    };
    if !valid_bookmark(cursor) {
        return None;
    }
    Some((
        items.iter().map(decode).collect::<Option<_>>()?,
        cursor.into(),
    ))
}
pub(super) fn decode_boards(document: &Value, size: i64) -> Option<BoardsPage> {
    let (boards, next_bookmark) = page(document, size, decode_board)?;
    Some(BoardsPage {
        boards,
        next_bookmark,
    })
}
pub(super) fn decode_pins(document: &Value, size: i64) -> Option<PinsPage> {
    let (pins, next_bookmark) = page(document, size, decode_pin)?;
    Some(PinsPage {
        pins,
        next_bookmark,
    })
}
pub(super) fn decode_sections(document: &Value, size: i64) -> Option<BoardSectionsPage> {
    let (sections, next_bookmark) = page(document, size, |value| {
        let Board { id, name } = decode_board(value)?;
        Some(BoardSection { id, name })
    })?;
    Some(BoardSectionsPage {
        sections,
        next_bookmark,
    })
}
