# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Miro board reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Generic, TypeVar
from urllib.parse import quote, urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    GET_BOARD_DEFINITION,
    GET_BOARD_ITEM_DEFINITION,
    LIST_BOARD_ITEMS_DEFINITION,
    LIST_BOARD_MEMBERS_DEFINITION,
    LIST_BOARDS_DEFINITION,
)
from .models import (
    BoardItemMetadata,
    BoardItemsPage,
    BoardMember,
    BoardMembersPage,
    BoardMetadata,
    BoardsPage,
    GetBoardInput,
    GetBoardItemInput,
    ListBoardItemsInput,
    ListBoardMembersInput,
    ListBoardsInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    document: object = None
    retry_after: float = 0
    error: str = ""


class Client:
    """Resolve a Bearer token per call and read boards, items, or members."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Miro configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Miro request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_board(self) -> GetBoardOperation:
        """Bind the getBoard Query to this client."""
        return GetBoardOperation(self)

    def list_boards(self) -> ListBoardsOperation:
        """Bind the listBoards Query to this client."""
        return ListBoardsOperation(self)

    def list_board_items(self) -> ListBoardItemsOperation:
        """Bind the listBoardItems Query to this client."""
        return ListBoardItemsOperation(self)

    def get_board_item(self) -> GetBoardItemOperation:
        """Bind the getBoardItem Query to this client."""
        return GetBoardItemOperation(self)

    def list_board_members(self) -> ListBoardMembersOperation:
        """Bind the listBoardMembers Query to this client."""
        return ListBoardMembersOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, path: str) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.access_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(token):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={"Accept": "application/json", "Authorization": "Bearer " + token},
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if response.status_code != 200:
                return _Exchange(status=response.status_code, retry_after=retry_after)
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            try:
                wire = body.decode("utf-8")
                document = json.loads(wire, parse_constant=_reject_json_constant)
                if token in wire or _reflects_token(document, token):
                    raise ValueError("Miro response reflects its credential")
            except (ValueError, RecursionError):
                return _Exchange(status=response.status_code, error="protocol")
            return _Exchange(status=response.status_code, document=document)
        finally:
            await response.aclose()


_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


class _MiroRead(Generic[_Input, _Output]):
    _definition: QueryDefinition
    _input_type: type[_Input]
    _empty_output: type[_Output]
    _success_branch = "listed"
    _has_not_found = True

    def __init__(self, client: Client) -> None:
        """Bind a Miro client for credential resolution and provider requests."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Read and classify one provider response, including retryable failures."""
        try:
            if not isinstance(input, self._input_type):
                raise ValueError("Invalid Miro query input")
            path = self._path(input)
        except ValueError:
            return self._terminal("defect", FailureKind.VALIDATION, "Invalid Miro query input")
        exchange = await self.client._get(call, path)
        if exchange.error == "credential":
            return self._terminal(
                "defect", FailureKind.AUTHENTICATION, "Miro credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return self._retry(FailureKind.TRANSPORT, "Miro request failed")
        if exchange.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "Miro rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Miro is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404 and self._has_not_found:
            return self._terminal("notFound", FailureKind.NOT_FOUND, "Miro did not expose the resource")
        if exchange.status != 200:
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Miro rejected HTTP {exchange.status}"
            )
        if exchange.error == "too_large":
            return self._terminal(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Miro response exceeded the configured limit",
            )
        if exchange.error == "interrupted":
            return self._retry(FailureKind.TRANSPORT, "Miro response was interrupted")
        try:
            if exchange.error:
                raise ValueError("Miro returned invalid JSON")
            output = self._decode(_object(exchange.document), input)
        except ValueError:
            return self._terminal("invalidResponse", FailureKind.PROTOCOL, "Miro returned invalid JSON")
        return QueryAttempt.branch_result(self._success_branch, output, Receipt())

    def _path(self, input: _Input) -> str:
        raise NotImplementedError

    def _decode(self, document: dict[str, Any], input: _Input) -> _Output:
        raise NotImplementedError

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            branch,
            self._empty_output(),
            Receipt(),
            Failure(kind, "miro", self._definition.operation.operation_id, message),
        )

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(
            Failure(kind, "miro", self._definition.operation.operation_id, message), delay
        )


class GetBoardOperation(_MiroRead[GetBoardInput, BoardMetadata]):
    """Read one board's ID and name."""

    _definition = GET_BOARD_DEFINITION
    _input_type = GetBoardInput
    _empty_output = BoardMetadata
    _success_branch = "found"

    def _path(self, input: GetBoardInput) -> str:
        return _board_path(input.board_id)

    def _decode(self, document: dict[str, Any], input: GetBoardInput) -> BoardMetadata:
        board = _board(document)
        if board.id != input.board_id or document.get("type") != "board":
            raise ValueError("Miro returned a mismatched board")
        return board


class ListBoardsOperation(_MiroRead[ListBoardsInput, BoardsPage]):
    """Read one offset page of accessible boards with an optional search."""

    _definition = LIST_BOARDS_DEFINITION
    _input_type = ListBoardsInput
    _empty_output = BoardsPage
    _has_not_found = False

    def _path(self, input: ListBoardsInput) -> str:
        query = _page_query(input.offset, input.limit)
        _validate_text(input.query, 500)
        if input.query:
            query["query"] = input.query
        return "/boards?" + urlencode(sorted(query.items()))

    def _decode(self, document: dict[str, Any], input: ListBoardsInput) -> BoardsPage:
        total = _page_total(document, input.offset)
        return BoardsPage(tuple(_board(row) for row in _rows(document)), input.offset, total)


class ListBoardItemsOperation(_MiroRead[ListBoardItemsInput, BoardItemsPage]):
    """Read one cursor page of items on a board."""

    _definition = LIST_BOARD_ITEMS_DEFINITION
    _input_type = ListBoardItemsInput
    _empty_output = BoardItemsPage

    def _path(self, input: ListBoardItemsInput) -> str:
        _validate_text(input.cursor, 1024)
        if type(input.limit) is not int or not 10 <= input.limit <= 50:
            raise ValueError("Invalid Miro item page limit")
        query = {"limit": str(input.limit)}
        if input.cursor:
            query["cursor"] = input.cursor
        return _board_path(input.board_id) + "/items?" + urlencode(sorted(query.items()))

    def _decode(self, document: dict[str, Any], input: ListBoardItemsInput) -> BoardItemsPage:
        cursor = _optional_text(document.get("cursor"))
        if len(cursor.encode("utf-8")) > 1024:
            raise ValueError("Invalid Miro item page cursor")
        return BoardItemsPage(tuple(_item(row) for row in _rows(document)), cursor)


class GetBoardItemOperation(_MiroRead[GetBoardItemInput, BoardItemMetadata]):
    """Read the identity, type, and available text of one board item."""

    _definition = GET_BOARD_ITEM_DEFINITION
    _input_type = GetBoardItemInput
    _empty_output = BoardItemMetadata
    _success_branch = "found"

    def _path(self, input: GetBoardItemInput) -> str:
        return _board_path(input.board_id) + "/items/" + _path_segment(input.item_id)

    def _decode(self, document: dict[str, Any], input: GetBoardItemInput) -> BoardItemMetadata:
        item = _item(document)
        if item.id != input.item_id:
            raise ValueError("Miro returned a mismatched item")
        return item


class ListBoardMembersOperation(_MiroRead[ListBoardMembersInput, BoardMembersPage]):
    """Read one offset page of members shown on a board."""

    _definition = LIST_BOARD_MEMBERS_DEFINITION
    _input_type = ListBoardMembersInput
    _empty_output = BoardMembersPage

    def _path(self, input: ListBoardMembersInput) -> str:
        query = _page_query(input.offset, input.limit)
        return _board_path(input.board_id) + "/members?" + urlencode(sorted(query.items()))

    def _decode(self, document: dict[str, Any], input: ListBoardMembersInput) -> BoardMembersPage:
        total = _page_total(document, input.offset)
        members = tuple(
            BoardMember(_required_text(row.get("id")), _required_text(row.get("role")))
            for row in _rows(document)
        )
        return BoardMembersPage(members, input.offset, total)


def _path_segment(value: str) -> str:
    if (
        not isinstance(value, str)
        or not value
        or value in {".", ".."}
        or len(value.encode("utf-8")) > 256
        or any(ord(char) < 32 or 127 <= ord(char) <= 159 or char in "/?#" for char in value)
    ):
        raise ValueError("Invalid Miro identifier")
    return quote(value, safe="$&+:=@")


def _board_path(board_id: str) -> str:
    return "/boards/" + _path_segment(board_id)


def _validate_text(value: str, byte_limit: int) -> None:
    if (
        not isinstance(value, str)
        or len(value.encode("utf-8")) > byte_limit
        or "\r" in value
        or "\n" in value
    ):
        raise ValueError("Invalid Miro query or cursor")


def _page_query(offset: int, limit: int) -> dict[str, str]:
    if (
        type(offset) is not int
        or not 0 <= offset <= (1 << 63) - 1
        or type(limit) is not int
        or not 1 <= limit <= 50
    ):
        raise ValueError("Invalid Miro page bounds")
    return {"offset": str(offset), "limit": str(limit)}


def _page_total(document: dict[str, Any], offset: int) -> int:
    actual, total = document.get("offset"), document.get("total")
    if (
        type(actual) is not int
        or actual != offset
        or type(total) is not int
        or not 0 <= total <= (1 << 63) - 1
    ):
        raise ValueError("Miro returned invalid page bounds")
    return total


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Miro returned invalid object")
    return value


def _rows(document: dict[str, Any]) -> tuple[dict[str, Any], ...]:
    value = document.get("data")
    if not isinstance(value, list):
        raise ValueError("Miro returned invalid page data")
    return tuple(_object(row) for row in value)


def _required_text(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("Miro omitted a required text field")
    return value


def _optional_text(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Miro returned invalid text")
    return value


def _board(document: dict[str, Any]) -> BoardMetadata:
    name = _required_text(document.get("name"))
    if not name.strip():
        raise ValueError("Miro returned a board without a name")
    return BoardMetadata(_required_text(document.get("id")), name)


def _item(document: dict[str, Any]) -> BoardItemMetadata:
    data = document.get("data")
    content = "" if data is None else _optional_text(_object(data).get("content"))
    return BoardItemMetadata(
        _required_text(document.get("id")), _required_text(document.get("type")), content
    )


def _reject_json_constant(_: str) -> None:
    raise ValueError("Miro returned invalid JSON")


def _reflects_token(value: object, token: str) -> bool:
    if isinstance(value, str):
        return token in value
    if isinstance(value, list):
        return any(_reflects_token(item, token) for item in value)
    if isinstance(value, dict):
        return any(_reflects_token(item, token) for item in value.values())
    return False
