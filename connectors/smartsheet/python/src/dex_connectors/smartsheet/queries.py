# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Smartsheet row, column, folder, and workspace reads."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, ClassVar, Generic, TypeVar
from urllib.parse import quote_plus

from dex_connectors.sdk import Call, FailureKind, QueryAttempt, QueryDefinition

from . import models
from ._generated import definitions
from .client import Client, _failed, _integer, _object, _string

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_MAX_SMARTSHEET_ID = 2**53 - 1


class _ResourceQuery(Generic[_Input, _Output]):
    _definition: ClassVar[QueryDefinition]
    _empty: Callable[[], _Output]
    _success: ClassVar[str] = "found"
    _not_found: ClassVar[str] = "notFound"
    _invalid_input: ClassVar[str]

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Resolve the request and classify the provider response."""
        operation = self._definition.operation.operation_id
        path = self._path(input)
        if path is None:
            return _failed(operation, "defect", self._empty(), FailureKind.VALIDATION, self._invalid_input)
        return await self._client.invoke_get(
            call,
            operation,
            path,
            self._empty(),
            self._success,
            self._not_found,
            self._decode,
        )

    def _path(self, input: _Input) -> str | None:
        raise NotImplementedError

    def _decode(self, body: Any) -> _Output:
        raise NotImplementedError


class GetRowOperation(_ResourceQuery[models.GetRowInput, models.SheetRow]):
    """Read one row and preserve the provider's cell values."""

    _definition = definitions.GET_ROW_DEFINITION
    _empty = models.SheetRow
    _invalid_input = "sheetId and rowId must be positive safe integers"

    def _path(self, input: models.GetRowInput) -> str | None:
        if not _valid_id(input.sheet_id) or not _valid_id(input.row_id):
            return None
        return f"/sheets/{input.sheet_id}/rows/{input.row_id}"

    def _decode(self, body: Any) -> models.SheetRow:
        return _decode_sheet_row(body)


class ListColumnsOperation(_ResourceQuery[models.ListColumnsInput, models.ColumnPage]):
    """Read one numbered page of a sheet's column definitions."""

    _definition = definitions.LIST_COLUMNS_DEFINITION
    _empty = models.ColumnPage
    _success = "listed"
    _not_found = "providerRejected"
    _invalid_input = "sheet ID or page is invalid"

    def _path(self, input: models.ListColumnsInput) -> str | None:
        if not _valid_id(input.sheet_id) or type(input.page) is not int or not 0 <= input.page < 2**63:
            return None
        return f"/sheets/{input.sheet_id}/columns?page={input.page or 1}"

    def _decode(self, body: Any) -> models.ColumnPage:
        page = _object(body)
        number, count = _integer(page, "pageNumber"), _integer(page, "totalCount")
        if not 1 <= number < 2**63 or not 0 <= count < 2**63:
            raise ValueError("invalid Smartsheet column pagination")
        return models.ColumnPage(tuple(_decode_column(entry) for entry in _entries(page)), number, count)


class GetColumnOperation(_ResourceQuery[models.GetColumnInput, models.ColumnSummary]):
    """Read one column's identity, heading, and provider type."""

    _definition = definitions.GET_COLUMN_DEFINITION
    _empty = models.ColumnSummary
    _invalid_input = "sheet or column ID is invalid"

    def _path(self, input: models.GetColumnInput) -> str | None:
        if not _valid_id(input.sheet_id) or not _valid_id(input.column_id):
            return None
        return f"/sheets/{input.sheet_id}/columns/{input.column_id}"

    def _decode(self, body: Any) -> models.ColumnSummary:
        return _decode_column(body)


class GetFolderOperation(_ResourceQuery[models.GetFolderInput, models.FolderSummary]):
    """Read one folder's identity and display name."""

    _definition = definitions.GET_FOLDER_DEFINITION
    _empty = models.FolderSummary
    _invalid_input = "folder ID is invalid"

    def _path(self, input: models.GetFolderInput) -> str | None:
        if not _valid_id(input.folder_id):
            return None
        return f"/folders/{input.folder_id}/metadata"

    def _decode(self, body: Any) -> models.FolderSummary:
        identity, name = _named_resource(body)
        return models.FolderSummary(identity, name)


class ListWorkspacesOperation(_ResourceQuery[models.ListWorkspacesInput, models.WorkspacePage]):
    """List workspaces and retain the provider's continuation token."""

    _definition = definitions.LIST_WORKSPACES_DEFINITION
    _empty = models.WorkspacePage
    _success = "listed"
    _not_found = "providerRejected"
    _invalid_input = "workspace page selection is invalid"

    def _path(self, input: models.ListWorkspacesInput) -> str | None:
        if type(input.max_items) is not int or not isinstance(input.last_key, str):
            return None
        maximum = input.max_items or 100
        try:
            key_bytes = input.last_key.encode()
        except UnicodeEncodeError:
            return None
        if not 100 <= maximum <= 1000 or len(key_bytes) > 1024:
            return None
        path = f"/workspaces?paginationType=token&maxItems={maximum}"
        if input.last_key:
            path += "&lastKey=" + quote_plus(input.last_key)
        return path

    def _decode(self, body: Any) -> models.WorkspacePage:
        page = _object(body)
        return models.WorkspacePage(
            tuple(_decode_workspace(entry) for entry in _entries(page)),
            _string(page, "lastKey"),
        )


class GetWorkspaceOperation(_ResourceQuery[models.GetWorkspaceInput, models.WorkspaceSummary]):
    """Read one workspace's identity and display name."""

    _definition = definitions.GET_WORKSPACE_DEFINITION
    _empty = models.WorkspaceSummary
    _invalid_input = "workspace ID is invalid"

    def _path(self, input: models.GetWorkspaceInput) -> str | None:
        if not _valid_id(input.workspace_id):
            return None
        return f"/workspaces/{input.workspace_id}/metadata"

    def _decode(self, body: Any) -> models.WorkspaceSummary:
        return _decode_workspace(body)


def _valid_id(value: object) -> bool:
    return type(value) is int and 0 < value <= _MAX_SMARTSHEET_ID


def _decode_sheet_row(value: Any) -> models.SheetRow:
    row = _object(value)
    identity, cells = _integer(row, "id"), row.get("cells")
    if not _valid_id(identity) or not isinstance(cells, list):
        raise ValueError("invalid Smartsheet row")
    return models.SheetRow(identity, tuple(cells))


def _decode_column(value: Any) -> models.ColumnSummary:
    column = _object(value)
    identity, title, column_type = _integer(column, "id"), _string(column, "title"), _string(column, "type")
    if not _valid_id(identity) or not title or not column_type:
        raise ValueError("invalid Smartsheet column")
    return models.ColumnSummary(identity, title, column_type)


def _decode_workspace(value: Any) -> models.WorkspaceSummary:
    identity, name = _named_resource(value)
    return models.WorkspaceSummary(identity, name)


def _named_resource(value: Any) -> tuple[int, str]:
    resource = _object(value)
    identity, name = _integer(resource, "id"), _string(resource, "name")
    if not _valid_id(identity) or not name:
        raise ValueError("invalid Smartsheet metadata")
    return identity, name


def _entries(page: dict[str, Any]) -> list[Any]:
    entries = page.get("data")
    if not isinstance(entries, list):
        raise ValueError("missing Smartsheet page data")
    return entries
