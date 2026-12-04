// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError},
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// List one page of accessible boards.
pub struct ListBoardsOperation(Arc<Client>);

impl Client {
    /// List one page of accessible boards.
    pub fn list_boards(self: &Arc<Self>) -> ListBoardsOperation {
        ListBoardsOperation(Arc::clone(self))
    }
}

impl Query for ListBoardsOperation {
    type Input = ListBoardsInput;
    type Output = BoardsPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBoards::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = list_boards_path(input) else {
            return rejected(
                "listBoards",
                "defect",
                FailureKind::Validation,
                "Search text, offset, or board page size is invalid",
            );
        };
        read(
            &self.0,
            call,
            "listBoards",
            "listed",
            false,
            &path,
            |body| decode_boards(body, input.offset),
        )
    }
}

/// Bind listBoards to a Dex Step with a Miro connection.
pub fn new_list_boards_step<Input>(
    config: QueryStepConfig<Input, ListBoardsOperation>,
) -> Result<QueryStep<Input, ListBoardsOperation>, ValidationError> {
    if config.connection.provider != "miro" {
        return Err(ValidationError::new("Miro connection provider differs"));
    }
    QueryStep::new(config)
}

/// Read one board identity and title.
pub struct GetBoardOperation(Arc<Client>);

impl Client {
    /// Read one board identity and title.
    pub fn get_board(self: &Arc<Self>) -> GetBoardOperation {
        GetBoardOperation(Arc::clone(self))
    }
}

impl Query for GetBoardOperation {
    type Input = GetBoardInput;
    type Output = BoardMetadata;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetBoard::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = board_path(&input.board_id) else {
            return rejected(
                "getBoard",
                "defect",
                FailureKind::Validation,
                "Board ID must be 1–256 printable bytes",
            );
        };
        read(&self.0, call, "getBoard", "found", true, &path, |body| {
            decode_board(body, &input.board_id)
        })
    }
}

/// Bind getBoard to a Dex Step with a Miro connection.
pub fn new_get_board_step<Input>(
    config: QueryStepConfig<Input, GetBoardOperation>,
) -> Result<QueryStep<Input, GetBoardOperation>, ValidationError> {
    if config.connection.provider != "miro" {
        return Err(ValidationError::new("Miro connection provider differs"));
    }
    QueryStep::new(config)
}

/// List one cursor page of board items.
pub struct ListBoardItemsOperation(Arc<Client>);

impl Client {
    /// List one cursor page of board items.
    pub fn list_board_items(self: &Arc<Self>) -> ListBoardItemsOperation {
        ListBoardItemsOperation(Arc::clone(self))
    }
}

impl Query for ListBoardItemsOperation {
    type Input = ListBoardItemsInput;
    type Output = BoardItemsPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBoardItems::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = list_items_path(input) else {
            return rejected(
                "listBoardItems",
                "defect",
                FailureKind::Validation,
                "Board ID, item page size, or cursor is invalid",
            );
        };
        read(
            &self.0,
            call,
            "listBoardItems",
            "listed",
            true,
            &path,
            decode_items,
        )
    }
}

/// Bind listBoardItems to a Dex Step with a Miro connection.
pub fn new_list_board_items_step<Input>(
    config: QueryStepConfig<Input, ListBoardItemsOperation>,
) -> Result<QueryStep<Input, ListBoardItemsOperation>, ValidationError> {
    if config.connection.provider != "miro" {
        return Err(ValidationError::new("Miro connection provider differs"));
    }
    QueryStep::new(config)
}

/// Read one board item.
pub struct GetBoardItemOperation(Arc<Client>);

impl Client {
    /// Read one board item.
    pub fn get_board_item(self: &Arc<Self>) -> GetBoardItemOperation {
        GetBoardItemOperation(Arc::clone(self))
    }
}

impl Query for GetBoardItemOperation {
    type Input = GetBoardItemInput;
    type Output = BoardItemMetadata;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetBoardItem::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = item_path(input) else {
            return rejected(
                "getBoardItem",
                "defect",
                FailureKind::Validation,
                "Board and item IDs are required",
            );
        };
        read(
            &self.0,
            call,
            "getBoardItem",
            "found",
            true,
            &path,
            |body| decode_item(body, &input.item_id),
        )
    }
}

/// Bind getBoardItem to a Dex Step with a Miro connection.
pub fn new_get_board_item_step<Input>(
    config: QueryStepConfig<Input, GetBoardItemOperation>,
) -> Result<QueryStep<Input, GetBoardItemOperation>, ValidationError> {
    if config.connection.provider != "miro" {
        return Err(ValidationError::new("Miro connection provider differs"));
    }
    QueryStep::new(config)
}

/// List one page of board members.
pub struct ListBoardMembersOperation(Arc<Client>);

impl Client {
    /// List one page of board members.
    pub fn list_board_members(self: &Arc<Self>) -> ListBoardMembersOperation {
        ListBoardMembersOperation(Arc::clone(self))
    }
}

impl Query for ListBoardMembersOperation {
    type Input = ListBoardMembersInput;
    type Output = BoardMembersPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBoardMembers::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let Some(path) = list_members_path(input) else {
            return rejected(
                "listBoardMembers",
                "defect",
                FailureKind::Validation,
                "Board ID, offset, or member page size is invalid",
            );
        };
        read(
            &self.0,
            call,
            "listBoardMembers",
            "listed",
            true,
            &path,
            |body| decode_members(body, input.offset),
        )
    }
}

/// Bind listBoardMembers to a Dex Step with a Miro connection.
pub fn new_list_board_members_step<Input>(
    config: QueryStepConfig<Input, ListBoardMembersOperation>,
) -> Result<QueryStep<Input, ListBoardMembersOperation>, ValidationError> {
    if config.connection.provider != "miro" {
        return Err(ValidationError::new("Miro connection provider differs"));
    }
    QueryStep::new(config)
}

fn read<Output: Default + Serialize>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    success: &str,
    recognizes_not_found: bool,
    path: &str,
    decode: impl FnOnce(&[u8]) -> Option<Output>,
) -> QueryAttempt<Output> {
    let token = match client.resolve_token(call) {
        Ok(token) => token,
        Err(message) => return rejected(operation, "defect", FailureKind::Authentication, message),
    };
    let mut response = match client.send(&token, path) {
        Ok(response) => response,
        Err(ProviderHttpError::Transport(error)) => {
            if let Some(status) = error.status {
                let delay = error.retry_after().map_or(0.0, retry_after);
                if let Some(result) =
                    classify_status(operation, status, delay, recognizes_not_found)
                {
                    return result;
                }
            }
            return retry(
                operation,
                FailureKind::Transport,
                "Miro request failed",
                0.0,
            );
        }
        Err(_) => {
            return retry(
                operation,
                FailureKind::Transport,
                "Miro request failed",
                0.0,
            );
        }
    };
    let delay = response
        .headers()
        .get("Retry-After")
        .map_or(0.0, retry_after);
    if let Some(result) = classify_status(operation, response.status(), delay, recognizes_not_found)
    {
        return result;
    }
    match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(body) => {
            let credential = token.reveal().as_bytes();
            if !body
                .windows(credential.len())
                .any(|window| window == credential)
                && let Some(value) = decode(&body)
                && let Ok(projected) = serde_json::to_value(&value)
                && !reflects_token(&projected, token.reveal())
            {
                return QueryAttempt::branch(success, value, Receipt::default(), None);
            }
            rejected(
                operation,
                "invalidResponse",
                FailureKind::Protocol,
                "Miro returned unusable JSON",
            )
        }
        Err(ProviderHttpError::BodyTooLarge(_)) => rejected(
            operation,
            "invalidResponse",
            FailureKind::ResponseTooLarge,
            "Miro response exceeded the configured limit",
        ),
        Err(_) => retry(
            operation,
            FailureKind::Transport,
            "Miro response was interrupted",
            0.0,
        ),
    }
}

fn reflects_token(value: &Value, token: &str) -> bool {
    match value {
        Value::String(text) => text.contains(token),
        Value::Array(values) => values.iter().any(|item| reflects_token(item, token)),
        Value::Object(fields) => fields.values().any(|field| reflects_token(field, token)),
        _ => false,
    }
}

fn classify_status<Output: Default>(
    operation: &str,
    status: u16,
    delay: f64,
    recognizes_not_found: bool,
) -> Option<QueryAttempt<Output>> {
    Some(match status {
        200 => return None,
        429 => retry(
            operation,
            FailureKind::RateLimit,
            "Miro rate limited the request",
            delay,
        ),
        408 | 500.. => retry(
            operation,
            FailureKind::Availability,
            "Miro is temporarily unavailable",
            delay,
        ),
        404 if recognizes_not_found => rejected(
            operation,
            "notFound",
            FailureKind::NotFound,
            "Miro did not expose the resource",
        ),
        _ => rejected(
            operation,
            "providerRejected",
            FailureKind::ProviderRejection,
            "Miro rejected the request",
        ),
    })
}

fn retry_after(value: &str) -> f64 {
    providerhttp::parse_retry_after(value, SystemTime::now())
}

fn rejected<Output: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<Output> {
    QueryAttempt::branch(
        branch,
        Output::default(),
        Receipt::default(),
        Some(Failure::new(kind, "miro", operation, message)),
    )
}

fn retry<Output>(
    operation: &str,
    kind: FailureKind,
    message: &str,
    delay: f64,
) -> QueryAttempt<Output> {
    QueryAttempt::retry(Failure::new(kind, "miro", operation, message), delay)
}

fn list_boards_path(input: &ListBoardsInput) -> Option<String> {
    if input.offset < 0 || !(1..=50).contains(&input.limit) || !valid_query_text(&input.query, 500)
    {
        return None;
    }
    let mut values = page_values(input.limit, input.offset);
    if !input.query.is_empty() {
        values.insert("query".into(), vec![input.query.clone()]);
    }
    Some(format!(
        "/boards?{}",
        providerhttp::encode_query_values(&values)
    ))
}

fn list_items_path(input: &ListBoardItemsInput) -> Option<String> {
    let board = board_path(&input.board_id)?;
    if !(10..=50).contains(&input.limit) || !valid_query_text(&input.cursor, 1024) {
        return None;
    }
    let mut values = BTreeMap::from([("limit".into(), vec![input.limit.to_string()])]);
    if !input.cursor.is_empty() {
        values.insert("cursor".into(), vec![input.cursor.clone()]);
    }
    Some(format!(
        "{board}/items?{}",
        providerhttp::encode_query_values(&values)
    ))
}

fn item_path(input: &GetBoardItemInput) -> Option<String> {
    let board = board_path(&input.board_id)?;
    Some(format!("{board}/items/{}", path_id(&input.item_id)?))
}

fn list_members_path(input: &ListBoardMembersInput) -> Option<String> {
    let board = board_path(&input.board_id)?;
    if input.offset < 0 || !(1..=50).contains(&input.limit) {
        return None;
    }
    let values = page_values(input.limit, input.offset);
    Some(format!(
        "{board}/members?{}",
        providerhttp::encode_query_values(&values)
    ))
}

fn page_values(limit: i64, offset: i64) -> BTreeMap<String, Vec<String>> {
    BTreeMap::from([
        ("limit".into(), vec![limit.to_string()]),
        ("offset".into(), vec![offset.to_string()]),
    ])
}

fn board_path(id: &str) -> Option<String> {
    Some(format!("/boards/{}", path_id(id)?))
}

fn valid_query_text(value: &str, maximum_bytes: usize) -> bool {
    value.len() <= maximum_bytes && !value.contains(['\r', '\n'])
}

fn path_id(id: &str) -> Option<String> {
    use std::fmt::Write;
    if id.is_empty()
        || id.len() > 256
        || matches!(id, "." | "..")
        || id
            .chars()
            .any(|character| character.is_control() || matches!(character, '/' | '?' | '#'))
    {
        return None;
    }
    let mut path = String::with_capacity(id.len());
    for byte in id.bytes() {
        if byte.is_ascii_alphanumeric() || b"-._~$&+:=@".contains(&byte) {
            path.push(char::from(byte));
        } else {
            write!(&mut path, "%{byte:02X}").expect("writing a String succeeds");
        }
    }
    Some(path)
}

#[derive(Deserialize)]
struct OffsetPage<Resource> {
    data: Vec<Resource>,
    offset: i64,
    total: i64,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct BoardResource {
    id: String,
    name: String,
    #[serde(rename = "type")]
    item_type: String,
}

impl BoardResource {
    fn project_view(self) -> Option<BoardMetadata> {
        (!self.id.is_empty() && !self.name.trim().is_empty()).then_some(BoardMetadata {
            id: self.id,
            name: self.name,
        })
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct ItemResource {
    id: String,
    #[serde(rename = "type")]
    item_type: String,
    data: Option<ItemContent>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct ItemContent {
    content: Option<String>,
}

impl ItemResource {
    fn project_view(self) -> Option<BoardItemMetadata> {
        if self.id.is_empty() || self.item_type.is_empty() {
            return None;
        }
        Some(BoardItemMetadata {
            id: self.id,
            item_type: self.item_type,
            content: self.data.and_then(|data| data.content).unwrap_or_default(),
        })
    }
}

fn decode_boards(body: &[u8], offset: i64) -> Option<BoardsPage> {
    let page: OffsetPage<BoardMetadata> = serde_json::from_slice(body).ok()?;
    if page.offset != offset
        || page.total < 0
        || page
            .data
            .iter()
            .any(|board| board.id.is_empty() || board.name.trim().is_empty())
    {
        return None;
    }
    Some(BoardsPage {
        boards: page.data,
        offset,
        total: page.total,
    })
}

fn decode_board(body: &[u8], id: &str) -> Option<BoardMetadata> {
    let board: BoardResource = serde_json::from_slice(body).ok()?;
    if board.id != id || board.item_type != "board" {
        return None;
    }
    board.project_view()
}

fn decode_items(body: &[u8]) -> Option<BoardItemsPage> {
    #[derive(Deserialize)]
    struct ItemPage {
        data: Vec<ItemResource>,
        cursor: Option<String>,
    }
    let page: ItemPage = serde_json::from_slice(body).ok()?;
    let cursor = page.cursor.unwrap_or_default();
    if cursor.len() > 1024 {
        return None;
    }
    Some(BoardItemsPage {
        items: page
            .data
            .into_iter()
            .map(ItemResource::project_view)
            .collect::<Option<_>>()?,
        cursor,
    })
}

fn decode_item(body: &[u8], id: &str) -> Option<BoardItemMetadata> {
    let item: ItemResource = serde_json::from_slice(body).ok()?;
    if item.id != id {
        return None;
    }
    item.project_view()
}

fn decode_members(body: &[u8], offset: i64) -> Option<BoardMembersPage> {
    let page: OffsetPage<BoardMember> = serde_json::from_slice(body).ok()?;
    if page.offset != offset
        || page.total < 0
        || page
            .data
            .iter()
            .any(|member| member.id.is_empty() || member.role.is_empty())
    {
        return None;
    }
    Some(BoardMembersPage {
        members: page.data,
        offset,
        total: page.total,
    })
}
