# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read bounded Pinterest resources through operation-specific Dex Queries."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Any, Generic, TypeVar
from urllib.parse import urlencode

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from ._generated import definitions
from .client import Client
from .models import (
    Board,
    BoardSection,
    BoardSectionsPage,
    BoardsPage,
    GetBoardInput,
    GetPinInput,
    ListBoardPinsInput,
    ListBoardSectionPinsInput,
    ListBoardSectionsInput,
    ListBoardsInput,
    ListPinsInput,
    Pin,
    PinsPage,
)

_Output = TypeVar("_Output")
_Entry = TypeVar("_Entry")
_PageInput = (
    ListBoardsInput | ListBoardPinsInput | ListBoardSectionPinsInput | ListBoardSectionsInput | ListPinsInput
)


def _numeric_id(value: object) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[0-9]{1,32}", value) is None:
        raise ValueError("invalid Pinterest ID")
    return value


def _bookmark(value: object) -> str:
    if not isinstance(value, str) or len(value.encode()) > 4096 or "\r" in value or "\n" in value:
        raise ValueError("invalid Pinterest bookmark")
    return value


def _name(entry: dict[str, Any]) -> str:
    value = entry.get("name")
    if not isinstance(value, str) or not value:
        raise ValueError("missing Pinterest name")
    return value


def _board(entry: dict[str, Any]) -> Board:
    return Board(_numeric_id(entry.get("id")), _name(entry))


def _section(entry: dict[str, Any]) -> BoardSection:
    return BoardSection(_numeric_id(entry.get("id")), _name(entry))


def _pin(entry: dict[str, Any]) -> Pin:
    title = entry.get("title")
    if title is not None and not isinstance(title, str):
        raise ValueError("invalid Pinterest title")
    return Pin(_numeric_id(entry.get("id")), _numeric_id(entry.get("board_id")), title or "")


def _page(
    document: dict[str, Any], limit: int, decode: Callable[[dict[str, Any]], _Entry]
) -> tuple[tuple[_Entry, ...], str]:
    items = document.get("items")
    if not isinstance(items, list) or len(items) > limit or any(not isinstance(item, dict) for item in items):
        raise ValueError("invalid Pinterest page")
    cursor = document.get("bookmark")
    return tuple(decode(item) for item in items), _bookmark(cursor) if cursor is not None else ""


class _PinterestRead(Generic[_Output]):
    def __init__(self, client: Client) -> None:
        self.client = client

    _definition: QueryDefinition
    _output: type[_Output]

    def definition(self) -> QueryDefinition:
        """Return this Query's generated manifest definition."""
        return self._definition

    def _failed(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._output(), Receipt(), self._failure(kind, message))

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "pinterest", self.definition().operation.operation_id, message)

    async def _read(
        self, call: Call, path: str, branch: str, decode: Callable[[dict[str, Any]], _Output]
    ) -> QueryAttempt[_Output]:
        exchange = await self.client.get(call, path)
        if exchange.error == "credential":
            return self._failed("defect", FailureKind.AUTHENTICATION, "connection credentials unavailable")
        if exchange.error in ("request", "refresh"):
            return QueryAttempt.retry(self._failure(FailureKind.TRANSPORT, "Pinterest request failed"), 0)
        if exchange.status == 429 or exchange.status == 408 or exchange.status >= 500:
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return QueryAttempt.retry(
                self._failure(kind, "Pinterest temporarily unavailable"), exchange.retry_after
            )
        if exchange.status == 404 and branch == "found":
            return self._failed("notFound", FailureKind.NOT_FOUND, "Pinterest resource was not found")
        if exchange.status != 200:
            return self._failed(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Pinterest rejected the request"
            )
        if exchange.error == "too_large":
            return self._failed(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "response exceeds configured limit"
            )
        if exchange.error:
            return QueryAttempt.retry(
                self._failure(FailureKind.TRANSPORT, "Pinterest response interrupted"), 0
            )
        try:
            document = json.loads(exchange.body)
            if not isinstance(document, dict):
                raise ValueError("expected a Pinterest object")
            result = decode(document)
        except (ValueError, RecursionError):
            return self._failed("invalidResponse", FailureKind.PROTOCOL, "Pinterest returned invalid JSON")
        return QueryAttempt.branch_result(branch, result, Receipt())


def _page_query(input: _PageInput) -> str:
    if not 0 <= input.page_size <= 250:
        raise ValueError("invalid Pinterest page size")
    parameters = {"page_size": str(input.page_size or 25)}
    if _bookmark(input.bookmark):
        parameters["bookmark"] = input.bookmark
    return urlencode(sorted(parameters.items()))


class GetBoardOperation(_PinterestRead[Board]):
    """Read /v5/boards/ through the GetBoard Query."""

    _definition = definitions.GET_BOARD_DEFINITION
    _output = Board

    async def invoke(self, call: Call, input: GetBoardInput) -> QueryAttempt[Board]:
        """Validate the request and project the Pinterest response."""
        try:
            path = f"/v5/boards/{_numeric_id(input.board_id)}"
        except ValueError:
            return self._failed("defect", FailureKind.VALIDATION, "invalid Pinterest query input")
        return await self._read(call, path, "found", _board)


class GetPinOperation(_PinterestRead[Pin]):
    """Read /v5/pins/ through the GetPin Query."""

    _definition = definitions.GET_PIN_DEFINITION
    _output = Pin

    async def invoke(self, call: Call, input: GetPinInput) -> QueryAttempt[Pin]:
        """Validate the request and project the Pinterest response."""
        try:
            path = f"/v5/pins/{_numeric_id(input.pin_id)}"
        except ValueError:
            return self._failed("defect", FailureKind.VALIDATION, "invalid Pinterest query input")
        return await self._read(call, path, "found", _pin)


class ListBoardsOperation(_PinterestRead[BoardsPage]):
    """Read /v5/boards through the ListBoards Query."""

    _definition = definitions.LIST_BOARDS_DEFINITION
    _output = BoardsPage

    async def invoke(self, call: Call, input: ListBoardsInput) -> QueryAttempt[BoardsPage]:
        """Validate the request and project the Pinterest response."""
        try:
            path = f"/v5/boards?{_page_query(input)}"
        except ValueError:
            return self._failed("defect", FailureKind.VALIDATION, "invalid Pinterest query input")
        return await self._read(
            call, path, "listed", lambda document: BoardsPage(*_page(document, input.page_size or 25, _board))
        )


class ListBoardPinsOperation(_PinterestRead[PinsPage]):
    """Read /v5/boards/ through the ListBoardPins Query."""

    _definition = definitions.LIST_BOARD_PINS_DEFINITION
    _output = PinsPage

    async def invoke(self, call: Call, input: ListBoardPinsInput) -> QueryAttempt[PinsPage]:
        """Validate the request and project the Pinterest response."""
        try:
            path = f"/v5/boards/{_numeric_id(input.board_id)}/pins?{_page_query(input)}"
        except ValueError:
            return self._failed("defect", FailureKind.VALIDATION, "invalid Pinterest query input")
        return await self._read(
            call, path, "listed", lambda document: PinsPage(*_page(document, input.page_size or 25, _pin))
        )


class ListBoardSectionsOperation(_PinterestRead[BoardSectionsPage]):
    """Read /v5/boards/ through the ListBoardSections Query."""

    _definition = definitions.LIST_BOARD_SECTIONS_DEFINITION
    _output = BoardSectionsPage

    async def invoke(self, call: Call, input: ListBoardSectionsInput) -> QueryAttempt[BoardSectionsPage]:
        """Validate the request and project the Pinterest response."""
        try:
            path = f"/v5/boards/{_numeric_id(input.board_id)}/sections?{_page_query(input)}"
        except ValueError:
            return self._failed("defect", FailureKind.VALIDATION, "invalid Pinterest query input")
        return await self._read(
            call,
            path,
            "listed",
            lambda document: BoardSectionsPage(*_page(document, input.page_size or 25, _section)),
        )


class ListBoardSectionPinsOperation(_PinterestRead[PinsPage]):
    """Read /v5/boards/ through the ListBoardSectionPins Query."""

    _definition = definitions.LIST_BOARD_SECTION_PINS_DEFINITION
    _output = PinsPage

    async def invoke(self, call: Call, input: ListBoardSectionPinsInput) -> QueryAttempt[PinsPage]:
        """Validate the request and project the Pinterest response."""
        try:
            board_id = _numeric_id(input.board_id)
            section_id = _numeric_id(input.section_id)
            path = f"/v5/boards/{board_id}/sections/{section_id}/pins?{_page_query(input)}"
        except ValueError:
            return self._failed("defect", FailureKind.VALIDATION, "invalid Pinterest query input")
        return await self._read(
            call, path, "listed", lambda document: PinsPage(*_page(document, input.page_size or 25, _pin))
        )


class ListPinsOperation(_PinterestRead[PinsPage]):
    """Read /v5/pins through the ListPins Query."""

    _definition = definitions.LIST_PINS_DEFINITION
    _output = PinsPage

    async def invoke(self, call: Call, input: ListPinsInput) -> QueryAttempt[PinsPage]:
        """Validate the request and project the Pinterest response."""
        try:
            path = f"/v5/pins?{_page_query(input)}"
        except ValueError:
            return self._failed("defect", FailureKind.VALIDATION, "invalid Pinterest query input")
        return await self._read(
            call, path, "listed", lambda document: PinsPage(*_page(document, input.page_size or 25, _pin))
        )
