# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Smartsheet writes with durable create dispatch and repeatable updates."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, ClassVar, Generic, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import models
from ._generated import definitions
from .client import Client, _Exchange, _object, _parse_provider_json
from .queries import _decode_column, _decode_sheet_row, _decode_workspace, _named_resource, _valid_id

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Identified = TypeVar(
    "_Identified",
    models.SheetRow,
    models.ColumnSummary,
    models.SheetSummary,
    models.FolderSummary,
    models.WorkspaceSummary,
)
_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


class _Mutation(Generic[_Input, _Output]):
    _definition: ClassVar[MutationDefinition]
    _empty: Callable[[], _Output]

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the Dex identity for local correlation without a provider header."""
        return IdempotencyKey(call_id)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "smartsheet", self._definition.operation.operation_id, message)

    def _branch(self, name: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(name, self._empty(), Receipt(), self._failure(kind, message))

    def _invalid(self, message: str) -> MutationAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, message)

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _classify_safe(self, response: _Exchange) -> MutationAttempt[_Output] | None:
        if response.error in ("credential", "invalid_credential"):
            return self._branch(
                "defect", FailureKind.AUTHENTICATION, "Smartsheet credentials are unavailable"
            )
        if response.status == 200:
            return None
        if _definite_refusal(response):
            if response.status == 404:
                return self._branch("notFound", FailureKind.NOT_FOUND, "Smartsheet did not find the resource")
            return self._branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Smartsheet rejected the request"
            )
        return self._retry(
            FailureKind.AVAILABILITY, "Smartsheet write outcome is unknown", response.retry_after
        )


class _Update(_Mutation[_Input, _Identified]):
    async def _update(
        self,
        call: Call,
        path: str,
        payload: Any,
        decode: Callable[[Any], _Identified],
    ) -> MutationAttempt[_Identified]:
        response = await self._client._request(call, "PUT", path, payload)
        failure = self._classify_safe(response)
        if failure is not None:
            return failure
        try:
            result = decode(_parse_provider_json(response.body))
        except (ValueError, TypeError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Smartsheet returned invalid update confirmation")
        return MutationAttempt.branch_result("updated", result, _receipt(call, str(result.id)))


class _Delete(_Mutation[_Input, _Output]):
    async def _delete(
        self,
        call: Call,
        path: str,
        identity: int,
        result: _Output,
    ) -> MutationAttempt[_Output]:
        response = await self._client._request(call, "DELETE", path)
        if (
            response.status == 404
            and call.context is not None
            and call.context.attempt > 1
            and _definite_refusal(response)
        ):
            return MutationAttempt.branch_result("deleted", result, _receipt(call, str(identity)))
        failure = self._classify_safe(response)
        if failure is not None:
            return failure
        try:
            _success_envelope(_parse_provider_json(response.body))
        except (ValueError, TypeError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Smartsheet returned invalid deletion confirmation")
        return MutationAttempt.branch_result("deleted", result, _receipt(call, str(identity)))


@dataclass(frozen=True, slots=True)
class _CreateRequest:
    path: str
    payload: Any
    lookup_parent: str
    lookup_suffix: str = ""


class _Create(_Mutation[_Input, _Identified]):
    _success: ClassVar[str] = "created"

    async def _create(
        self,
        call: Call,
        request: _CreateRequest,
        decode_result: Callable[[Any], _Identified],
        decode_lookup: Callable[[Any], _Identified],
        confirms: Callable[[_Identified, str], bool],
    ) -> MutationAttempt[_Identified]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._branch(
                "defect", FailureKind.LOCAL_DEFECT, "Smartsheet create checkpoint unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "Smartsheet create checkpoint unavailable")
        marker = decision.marker
        if marker is not None and marker.provider_id:
            saved_id = marker.provider_id
            if (
                saved_id.isascii()
                and saved_id.isdecimal()
                and len(saved_id) <= 16
                and _valid_id(int(saved_id))
            ):
                lookup = await self._client._request(
                    call, "GET", f"{request.lookup_parent}/{saved_id}{request.lookup_suffix}"
                )
                if lookup.status == 200 and not lookup.error:
                    try:
                        result = decode_lookup(_parse_provider_json(lookup.body))
                        if confirms(result, saved_id):
                            return MutationAttempt.branch_result(
                                self._success, result, _receipt(call, saved_id)
                            )
                    except (ValueError, TypeError, RecursionError):
                        pass
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._uncertain(_receipt(call, ""))
        prior = decision.prior_send_upper_bound or 0

        async def send(_: datetime) -> _Exchange:
            return await self._client._request(call, "POST", request.path, request.payload)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.AVAILABILITY, "Smartsheet dispatch could not be checkpointed")
        if response.error in ("credential", "invalid_credential"):
            return self._branch(
                "defect", FailureKind.AUTHENTICATION, "Smartsheet credentials are unavailable"
            )
        if response.status in (429, 503):
            await _allow_resend(fence)
            return self._retry(
                FailureKind.RATE_LIMIT, "Smartsheet temporarily refused creation", response.retry_after
            )
        if response.error or response.status not in (200, 201):
            if prior == 0 and _definite_refusal(response):
                await _allow_resend(fence)
                return self._branch(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "Smartsheet rejected creation"
                )
            return self._unknown(call, prior, response.retry_after)
        try:
            result = decode_result(_parse_provider_json(response.body))
        except (ValueError, TypeError, RecursionError):
            return self._unknown(call, prior, response.retry_after)
        try:
            await fence.record_provider_id(str(result.id))
        except (CheckpointError, DispatchNotAllowedError):
            # Retain the successful response after a lost checkpoint.
            pass
        return MutationAttempt.branch_result(self._success, result, _receipt(call, str(result.id)))

    def _unknown(self, call: Call, prior: int, delay: float) -> MutationAttempt[_Identified]:
        if prior + 1 < call.max_sends:
            return self._retry(FailureKind.AVAILABILITY, "Smartsheet create outcome is unknown", delay)
        return self._uncertain(Receipt())

    def _uncertain(self, receipt: Receipt) -> MutationAttempt[_Identified]:
        return MutationAttempt.uncertain(
            self._empty(),
            self._failure(FailureKind.AVAILABILITY, "Smartsheet creation cannot be confirmed"),
            receipt,
        )


class AddRowOperation(_Create[models.AddRowInput, models.SheetRow]):
    """Add a row with text cells and a durable send cap."""

    _definition = definitions.ADD_ROW_DEFINITION
    _empty = models.SheetRow
    _success = "added"

    async def invoke(self, call: Call, input: models.AddRowInput) -> MutationAttempt[models.SheetRow]:
        """Create a row, confirming saved rows before a resend."""
        if not _valid_id(input.sheet_id) or not _valid_cells(input.cells):
            return self._invalid("sheet ID or row cells are invalid")
        path = f"/sheets/{input.sheet_id}/rows"
        request = _CreateRequest(path, [{"cells": _cell_payload(input.cells)}], path)
        return await self._create(
            call, request, _row_result, _decode_sheet_row, lambda row, _: _cells_match(row, input.cells)
        )


class UpdateRowOperation(_Update[models.UpdateRowInput, models.SheetRow]):
    """Set one row's cell values."""

    _definition = definitions.UPDATE_ROW_DEFINITION
    _empty = models.SheetRow

    async def invoke(self, call: Call, input: models.UpdateRowInput) -> MutationAttempt[models.SheetRow]:
        """Write the supplied text cells as absolute values."""
        if not _valid_id(input.sheet_id) or not _valid_id(input.row_id) or not _valid_cells(input.cells):
            return self._invalid("sheet ID, row ID, or cells are invalid")
        return await self._update(
            call,
            f"/sheets/{input.sheet_id}/rows",
            [
                {"id": input.row_id, "cells": _cell_payload(input.cells)},
            ],
            _row_result,
        )


class DeleteRowOperation(_Delete[models.DeleteRowInput, models.DeleteRowOutput]):
    """Delete one row and confirm the requested removal."""

    _definition = definitions.DELETE_ROW_DEFINITION
    _empty = models.DeleteRowOutput

    async def invoke(
        self, call: Call, input: models.DeleteRowInput
    ) -> MutationAttempt[models.DeleteRowOutput]:
        """Delete the selected row."""
        if not _valid_id(input.sheet_id) or not _valid_id(input.row_id):
            return self._invalid("sheet ID or row ID is invalid")
        return await self._delete(
            call,
            f"/sheets/{input.sheet_id}/rows?ids={input.row_id}",
            input.row_id,
            models.DeleteRowOutput(input.row_id),
        )


class _CreateSheet(_Create[_Input, models.SheetSummary]):
    _empty = models.SheetSummary

    async def _in_parent(
        self, call: Call, path: str, name: str, column_title: str
    ) -> MutationAttempt[models.SheetSummary]:
        name, column_title = _trim(name), _trim(column_title)
        if not _valid_text(name, 255) or not _valid_text(column_title, 255):
            return self._invalid("sheet name or primary column title is invalid")
        request = _CreateRequest(
            path,
            {
                "name": name,
                "columns": [{"title": column_title, "primary": True, "type": "TEXT_NUMBER"}],
            },
            "/sheets",
        )
        return await self._create(
            call,
            request,
            _sheet_result,
            _sheet_summary,
            lambda sheet, saved_id: sheet.name == name and str(sheet.id) == saved_id,
        )


class CreateSheetInWorkspaceOperation(_CreateSheet[models.CreateSheetInWorkspaceInput]):
    """Create a sheet with a primary text column in a workspace."""

    _definition = definitions.CREATE_SHEET_IN_WORKSPACE_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateSheetInWorkspaceInput
    ) -> MutationAttempt[models.SheetSummary]:
        """Create the requested sheet in its workspace."""
        if not _valid_id(input.workspace_id):
            return self._invalid("workspace ID is invalid")
        return await self._in_parent(
            call, f"/workspaces/{input.workspace_id}/sheets", input.name, input.primary_column_title
        )


class CreateSheetInFolderOperation(_CreateSheet[models.CreateSheetInFolderInput]):
    """Create a sheet with a primary text column in a folder."""

    _definition = definitions.CREATE_SHEET_IN_FOLDER_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateSheetInFolderInput
    ) -> MutationAttempt[models.SheetSummary]:
        """Create the requested sheet in its folder."""
        if not _valid_id(input.folder_id):
            return self._invalid("folder ID is invalid")
        return await self._in_parent(
            call, f"/folders/{input.folder_id}/sheets", input.name, input.primary_column_title
        )


class AddColumnOperation(_Create[models.AddColumnInput, models.ColumnSummary]):
    """Add one text/number column at a zero-based index."""

    _definition = definitions.ADD_COLUMN_DEFINITION
    _empty = models.ColumnSummary
    _success = "added"

    async def invoke(self, call: Call, input: models.AddColumnInput) -> MutationAttempt[models.ColumnSummary]:
        """Add and confirm a column."""
        title = _trim(input.title)
        if (
            not _valid_id(input.sheet_id)
            or not _valid_text(title, 50)
            or type(input.index) is not int
            or not 0 <= input.index < 2**63
        ):
            return self._invalid("column input is invalid")
        path = f"/sheets/{input.sheet_id}/columns"
        request = _CreateRequest(path, [{"title": title, "type": "TEXT_NUMBER", "index": input.index}], path)
        return await self._create(
            call,
            request,
            _added_column,
            _decode_column,
            lambda column, saved_id: column.title == title and str(column.id) == saved_id,
        )


class UpdateColumnOperation(_Update[models.UpdateColumnInput, models.ColumnSummary]):
    """Rename a column without changing its type."""

    _definition = definitions.UPDATE_COLUMN_DEFINITION
    _empty = models.ColumnSummary

    async def invoke(
        self, call: Call, input: models.UpdateColumnInput
    ) -> MutationAttempt[models.ColumnSummary]:
        """Set an absolute column title."""
        title = _trim(input.title)
        if not _valid_id(input.sheet_id) or not _valid_id(input.column_id) or not _valid_text(title, 50):
            return self._invalid("column input is invalid")
        return await self._update(
            call,
            f"/sheets/{input.sheet_id}/columns/{input.column_id}",
            {"title": title},
            _column_result,
        )


class DeleteColumnOperation(_Delete[models.DeleteColumnInput, models.DeleteColumnOutput]):
    """Delete one column from a sheet."""

    _definition = definitions.DELETE_COLUMN_DEFINITION
    _empty = models.DeleteColumnOutput

    async def invoke(
        self, call: Call, input: models.DeleteColumnInput
    ) -> MutationAttempt[models.DeleteColumnOutput]:
        """Delete the selected column."""
        if not _valid_id(input.sheet_id) or not _valid_id(input.column_id):
            return self._invalid("column ID is invalid")
        return await self._delete(
            call,
            f"/sheets/{input.sheet_id}/columns/{input.column_id}",
            input.column_id,
            models.DeleteColumnOutput(input.column_id),
        )


class _CreateFolder(_Create[_Input, models.FolderSummary]):
    _empty = models.FolderSummary

    async def _in_parent(self, call: Call, path: str, name: str) -> MutationAttempt[models.FolderSummary]:
        name = _trim(name)
        if not _valid_text(name, 50):
            return self._invalid("folder name is invalid")
        request = _CreateRequest(path, {"name": name}, "/folders", "/metadata")
        return await self._create(
            call,
            request,
            _folder_result,
            _folder_summary,
            lambda folder, saved_id: folder.name == name and str(folder.id) == saved_id,
        )


class CreateFolderInWorkspaceOperation(_CreateFolder[models.CreateFolderInWorkspaceInput]):
    """Create a folder directly in a workspace."""

    _definition = definitions.CREATE_FOLDER_IN_WORKSPACE_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateFolderInWorkspaceInput
    ) -> MutationAttempt[models.FolderSummary]:
        """Create the folder in the selected workspace."""
        if not _valid_id(input.workspace_id):
            return self._invalid("workspace ID is invalid")
        return await self._in_parent(call, f"/workspaces/{input.workspace_id}/folders", input.name)


class CreateFolderInFolderOperation(_CreateFolder[models.CreateFolderInFolderInput]):
    """Create a folder below another folder."""

    _definition = definitions.CREATE_FOLDER_IN_FOLDER_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateFolderInFolderInput
    ) -> MutationAttempt[models.FolderSummary]:
        """Create the folder under its selected parent."""
        if not _valid_id(input.folder_id):
            return self._invalid("parent folder ID is invalid")
        return await self._in_parent(call, f"/folders/{input.folder_id}/folders", input.name)


class CreateWorkspaceOperation(_Create[models.CreateWorkspaceInput, models.WorkspaceSummary]):
    """Create one named workspace."""

    _definition = definitions.CREATE_WORKSPACE_DEFINITION
    _empty = models.WorkspaceSummary

    async def invoke(
        self, call: Call, input: models.CreateWorkspaceInput
    ) -> MutationAttempt[models.WorkspaceSummary]:
        """Create a workspace, checking saved identity before any resend."""
        name = _trim(input.name)
        if not _valid_text(name, 255):
            return self._invalid("workspace name is invalid")
        request = _CreateRequest("/workspaces", {"name": name}, "/workspaces", "/metadata")
        return await self._create(
            call,
            request,
            _workspace_result,
            _decode_workspace,
            lambda workspace, saved_id: workspace.name == name and str(workspace.id) == saved_id,
        )


class UpdateSheetOperation(_Update[models.UpdateSheetInput, models.SheetSummary]):
    """Rename one Smartsheet sheet."""

    _definition = definitions.UPDATE_SHEET_DEFINITION
    _empty = models.SheetSummary

    async def invoke(
        self, call: Call, input: models.UpdateSheetInput
    ) -> MutationAttempt[models.SheetSummary]:
        """Set an absolute sheet name."""
        name = _trim(input.name)
        if not _valid_id(input.sheet_id) or not _valid_text(name, 255):
            return self._invalid("sheet ID or name is invalid")
        return await self._update(call, f"/sheets/{input.sheet_id}", {"name": name}, _sheet_result)


class DeleteSheetOperation(_Delete[models.DeleteSheetInput, models.DeleteSheetOutput]):
    """Delete one Smartsheet sheet."""

    _definition = definitions.DELETE_SHEET_DEFINITION
    _empty = models.DeleteSheetOutput

    async def invoke(
        self, call: Call, input: models.DeleteSheetInput
    ) -> MutationAttempt[models.DeleteSheetOutput]:
        """Delete the selected sheet."""
        identity = input.sheet_id
        if not _valid_id(identity):
            return self._invalid("sheet ID is invalid")
        return await self._delete(call, f"/sheets/{identity}", identity, models.DeleteSheetOutput(identity))


class UpdateFolderOperation(_Update[models.UpdateFolderInput, models.FolderSummary]):
    """Rename one Smartsheet folder."""

    _definition = definitions.UPDATE_FOLDER_DEFINITION
    _empty = models.FolderSummary

    async def invoke(
        self, call: Call, input: models.UpdateFolderInput
    ) -> MutationAttempt[models.FolderSummary]:
        """Set an absolute folder name."""
        name = _trim(input.name)
        if not _valid_id(input.folder_id) or not _valid_text(name, 50):
            return self._invalid("folder ID or name is invalid")
        return await self._update(call, f"/folders/{input.folder_id}", {"name": name}, _folder_result)


class DeleteFolderOperation(_Delete[models.DeleteFolderInput, models.DeleteFolderOutput]):
    """Delete one Smartsheet folder."""

    _definition = definitions.DELETE_FOLDER_DEFINITION
    _empty = models.DeleteFolderOutput

    async def invoke(
        self, call: Call, input: models.DeleteFolderInput
    ) -> MutationAttempt[models.DeleteFolderOutput]:
        """Delete the selected folder."""
        identity = input.folder_id
        if not _valid_id(identity):
            return self._invalid("folder ID is invalid")
        return await self._delete(call, f"/folders/{identity}", identity, models.DeleteFolderOutput(identity))


class UpdateWorkspaceOperation(_Update[models.UpdateWorkspaceInput, models.WorkspaceSummary]):
    """Rename one Smartsheet workspace."""

    _definition = definitions.UPDATE_WORKSPACE_DEFINITION
    _empty = models.WorkspaceSummary

    async def invoke(
        self, call: Call, input: models.UpdateWorkspaceInput
    ) -> MutationAttempt[models.WorkspaceSummary]:
        """Set an absolute workspace name."""
        name = _trim(input.name)
        if not _valid_id(input.workspace_id) or not _valid_text(name, 255):
            return self._invalid("workspace ID or name is invalid")
        return await self._update(
            call, f"/workspaces/{input.workspace_id}", {"name": name}, _workspace_result
        )


class DeleteWorkspaceOperation(_Delete[models.DeleteWorkspaceInput, models.DeleteWorkspaceOutput]):
    """Delete one Smartsheet workspace."""

    _definition = definitions.DELETE_WORKSPACE_DEFINITION
    _empty = models.DeleteWorkspaceOutput

    async def invoke(
        self, call: Call, input: models.DeleteWorkspaceInput
    ) -> MutationAttempt[models.DeleteWorkspaceOutput]:
        """Delete the selected workspace."""
        identity = input.workspace_id
        if not _valid_id(identity):
            return self._invalid("workspace ID is invalid")
        return await self._delete(
            call, f"/workspaces/{identity}", identity, models.DeleteWorkspaceOutput(identity)
        )


def _receipt(call: Call, identity: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="smartsheet",
        provider_object_id=identity,
    )


def _definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        envelope = _object(_parse_provider_json(response.body))
    except (ValueError, TypeError, RecursionError):
        return False
    code, message = envelope.get("errorCode"), envelope.get("message")
    return (
        type(code) is int
        and -(2**63) <= code < 2**63
        and code != 0
        and isinstance(message, str)
        and bool(message)
        and "result" not in envelope
    )


async def _allow_resend(fence: Fence) -> None:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        # A lost checkpoint fails closed on the next attempt.
        pass


def _success_envelope(value: Any) -> dict[str, Any]:
    envelope = _object(value)
    code = envelope.get("resultCode")
    if type(code) is not int or code != 0 or envelope.get("message") != "SUCCESS":
        raise ValueError("invalid Smartsheet success envelope")
    return envelope


def _single_result(value: Any) -> Any:
    if not isinstance(value, list) or len(value) != 1:
        raise ValueError("expected one Smartsheet result")
    return value[0]


def _row_result(value: Any) -> models.SheetRow:
    envelope = _object(value)
    code = envelope.get("resultCode")
    if code is not None and (type(code) is not int or code != 0):
        raise ValueError("invalid Smartsheet row result")
    return _decode_sheet_row(_single_result(envelope.get("result")))


def _added_column(value: Any) -> models.ColumnSummary:
    return _decode_column(_single_result(_success_envelope(value).get("result")))


def _column_result(value: Any) -> models.ColumnSummary:
    return _decode_column(_success_envelope(value).get("result"))


def _sheet_result(value: Any) -> models.SheetSummary:
    return _sheet_summary(_success_envelope(value).get("result"))


def _sheet_summary(value: Any) -> models.SheetSummary:
    return models.SheetSummary(*_named_resource(value))


def _folder_result(value: Any) -> models.FolderSummary:
    return _folder_summary(_success_envelope(value).get("result"))


def _folder_summary(value: Any) -> models.FolderSummary:
    return models.FolderSummary(*_named_resource(value))


def _workspace_result(value: Any) -> models.WorkspaceSummary:
    return _decode_workspace(_success_envelope(value).get("result"))


_GO_WHITESPACE = (
    "\x09\x0a\x0b\x0c\x0d\x20\x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


def _trim(value: str) -> str:
    return value.strip(_GO_WHITESPACE)


def _valid_text(value: str, maximum: int) -> bool:
    try:
        return 0 < len(value.encode()) <= maximum
    except UnicodeEncodeError:
        return False


def _valid_cells(cells: Sequence[models.RowCellInput] | None) -> bool:
    if not cells or len(cells) > 1000:
        return False
    columns = set()
    for cell in cells:
        if not _valid_id(cell.column_id) or cell.column_id in columns or not _valid_text(cell.value, 4000):
            return False
        columns.add(cell.column_id)
    return True


def _cell_payload(cells: Sequence[models.RowCellInput] | None) -> list[dict[str, Any]]:
    return [{"columnId": cell.column_id, "value": cell.value} for cell in cells or ()]


def _cells_match(row: models.SheetRow, requested: Sequence[models.RowCellInput] | None) -> bool:
    values: dict[int, str] = {}
    for cell in row.cells or ():
        if not isinstance(cell, dict):
            continue
        key, value = cell.get("columnId"), cell.get("value")
        if type(key) is int and -(2**63) <= key < 2**63 and (isinstance(value, str) or value is None):
            values[key] = value or ""
    return all(values.get(cell.column_id) == cell.value for cell in requested or ())
