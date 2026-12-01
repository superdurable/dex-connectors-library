# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Workbook discovery, exact row matching, and fenced worksheet creation."""

from __future__ import annotations

import json
import math
from datetime import datetime
from functools import partial
from typing import TypeVar
from urllib.parse import parse_qs, quote_plus, unquote, urlsplit

from dex_connectors.sdk import (
    Call,
    CallID,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as defs
from .client import (
    Client,
    Credentials,
    GraphResponse,
    GraphTransportError,
    compact_json,
    path_escape,
    table_url,
    workbook_url,
)
from .models import (
    CreateWorksheetInput,
    CreateWorksheetOutput,
    FindTableRowInput,
    FindTableRowOutput,
    ListTableColumnsInput,
    ListTableColumnsOutput,
    ListWorkbooksInput,
    ListWorkbooksOutput,
    ListWorksheetsInput,
    ListWorksheetsOutput,
    TableColumn,
    TableRow,
    WorkbookItem,
    Worksheet,
)
from .operations import (
    _DEFINITE_REFUSAL_STATUSES,
    _DRIVE_ID,
    _QUERY_SELECT_COLUMNS,
    _QUERY_SELECT_VALUES,
    _WORKSHEET_ID,
    _check_location,
    _check_table,
    _check_worksheet,
    _decode_columns,
    _decode_range,
    _error_class,
    _failure,
    _key_identity,
    _mutation_outcome,
    _query_outcome,
    _read,
    _receipt,
    _retry_after,
    _status_kind,
    _tokens,
    _wire_cell,
)

_Output = TypeVar("_Output")
_SHEET_FIELDS = "?$select=id,name,position,visibility"
_WORKBOOK_SEARCH = "/root/search(q='.xlsx')"
_GRAPH_ORIGIN = "https://graph.microsoft.com"


class ListTableColumnsOperation:
    """Read a table's column IDs, positions, and names in order."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        if client is None:
            raise TypeError("Excel client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated column Query contract."""
        return defs.LIST_TABLE_COLUMNS_DEFINITION

    async def invoke(self, call: Call, input: ListTableColumnsInput) -> QueryAttempt[ListTableColumnsOutput]:
        """Validate the table location and decode its ordered columns."""
        operation = "listTableColumns"
        empty = ListTableColumnsOutput()
        try:
            _check_table(input.drive_id, input.workbook_id, input.table)
        except ValueError:
            return _query_branch(
                operation, "defect", empty, FailureKind.VALIDATION, "table location is invalid"
            )
        try:
            credential = await self.client.resolve_credentials(call)
        except Exception:
            return _query_branch(
                operation,
                "defect",
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable",
            )
        table = table_url(input.drive_id, input.workbook_id, input.table)
        response, outcome = await _read(
            self.client, call, credential, operation, "GET", table + "/columns" + _QUERY_SELECT_COLUMNS
        )
        if outcome is not None:
            return _query_outcome(outcome, empty)
        assert response is not None
        received = _receipt(self.client, call, response)
        try:
            columns = tuple(
                TableColumn(identifier, index, name)
                for index, (name, identifier) in enumerate(_decode_columns(response.body))
            )
        except ValueError:
            return _query_branch(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "provider returned invalid table columns",
                received,
            )
        return QueryAttempt.branch_result("listed", ListTableColumnsOutput(columns), received)


class FindTableRowOperation:
    """Find the first row with an exact typed cell match."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        if client is None:
            raise TypeError("Excel client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated lookup Query contract."""
        return defs.FIND_TABLE_ROW_DEFINITION

    async def invoke(self, call: Call, input: FindTableRowInput) -> QueryAttempt[FindTableRowOutput]:
        """Find a row without rewriting text or coercing Booleans to numbers."""
        operation = "findTableRow"
        empty = FindTableRowOutput(TableRow(values={}))
        try:
            _check_table(input.drive_id, input.workbook_id, input.table)
            if not input.column:
                raise ValueError("column is required")
            _wire_cell(input.value)
        except ValueError:
            return _query_branch(
                operation, "defect", empty, FailureKind.VALIDATION, "table, column, and value are required"
            )
        try:
            credential = await self.client.resolve_credentials(call)
        except Exception:
            return _query_branch(
                operation,
                "defect",
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable",
            )
        table = table_url(input.drive_id, input.workbook_id, input.table)
        columns_response, outcome = await _read(
            self.client, call, credential, operation, "GET", table + "/columns" + _QUERY_SELECT_COLUMNS
        )
        if outcome is not None:
            return _query_outcome(outcome, empty)
        assert columns_response is not None
        try:
            columns = tuple(name for name, _ in _decode_columns(columns_response.body))
        except ValueError:
            return _query_branch(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "provider returned invalid table columns",
                _receipt(self.client, call, columns_response),
            )
        try:
            selected = columns.index(input.column)
        except ValueError:
            return _query_branch(
                operation, "defect", empty, FailureKind.VALIDATION, "table has no column with that name"
            )
        response, outcome = await _read(
            self.client,
            call,
            columns_response.credential or credential,
            operation,
            "GET",
            table + "/dataBodyRange" + _QUERY_SELECT_VALUES,
        )
        if outcome is not None:
            return _query_outcome(outcome, empty)
        assert response is not None
        return _find_row(
            response,
            _receipt(self.client, call, response),
            columns,
            selected,
            input,
            self.client.config.max_cells,
        )


class ListWorksheetsOperation:
    """List one workbook's worksheet identities in workbook order."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        if client is None:
            raise TypeError("Excel client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated worksheet Query contract."""
        return defs.LIST_WORKSHEETS_DEFINITION

    async def invoke(self, call: Call, input: ListWorksheetsInput) -> QueryAttempt[ListWorksheetsOutput]:
        """Reject partial worksheet lists so callers can rely on completeness."""
        operation = "listWorksheets"
        empty = ListWorksheetsOutput()
        try:
            _check_location(input.drive_id, input.workbook_id)
        except ValueError:
            return _query_branch(
                operation, "defect", empty, FailureKind.VALIDATION, "workbook location is invalid"
            )
        try:
            credential = await self.client.resolve_credentials(call)
        except Exception:
            return _query_branch(
                operation,
                "defect",
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable",
            )
        target = workbook_url(input.drive_id, input.workbook_id) + "/worksheets" + _SHEET_FIELDS
        response, outcome = await _read(self.client, call, credential, operation, "GET", target)
        if outcome is not None:
            return _query_outcome(outcome, empty)
        assert response is not None
        received = _receipt(self.client, call, response)
        try:
            document = _object(json.loads(response.body))
            if _text(document, "@odata.nextLink"):
                raise ValueError("worksheet list is incomplete")
            worksheets = tuple(_worksheet(record) for record in _records(document))
            for sheet in worksheets:
                _check_worksheet(sheet.name)
                if not sheet.id or sheet.position < 0:
                    raise ValueError("invalid worksheet identity")
        except (ValueError, UnicodeError):
            return _query_branch(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "provider returned an invalid worksheet list",
                received,
            )
        return QueryAttempt.branch_result("listed", ListWorksheetsOutput(worksheets), received)


class ListWorkbooksOperation:
    """Return one page of Excel files with a continuation token."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        if client is None:
            raise TypeError("Excel client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated workbook search Query contract."""
        return defs.LIST_WORKBOOKS_DEFINITION

    async def invoke(self, call: Call, input: ListWorkbooksInput) -> QueryAttempt[ListWorkbooksOutput]:
        """Search a drive and return only workbook file metadata."""
        operation = "listWorkbooks"
        empty = ListWorkbooksOutput()
        token = input.page_token
        if (
            not _DRIVE_ID.fullmatch(input.drive_id)
            or len(token.encode("utf8", "surrogatepass")) > 4096
            or any(
                ord(char) < 32 or 127 <= ord(char) <= 159 or 0xD800 <= ord(char) <= 0xDFFF for char in token
            )
        ):
            return _query_branch(
                operation, "defect", empty, FailureKind.VALIDATION, "drive ID or page token is invalid"
            )
        try:
            credential = await self.client.resolve_credentials(call)
        except Exception:
            return _query_branch(
                operation,
                "defect",
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable",
            )
        target = (
            _GRAPH_ORIGIN
            + "/v1.0/drives/"
            + path_escape(input.drive_id)
            + _WORKBOOK_SEARCH
            + "?$select=id,name,file,parentReference"
        )
        if token:
            target += "&$skiptoken=" + quote_plus(token)
        response, outcome = await _read(self.client, call, credential, operation, "GET", target)
        if outcome is not None:
            return _query_outcome(outcome, empty)
        assert response is not None
        received = _receipt(self.client, call, response)
        try:
            output = _workbooks(response.body, input.drive_id)
        except (ValueError, UnicodeError):
            return _query_branch(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "provider returned an invalid workbook page",
                received,
            )
        return QueryAttempt.branch_result("listed", output, received)


class CreateWorksheetOperation:
    """Create a worksheet after checking its name and checkpointing the send."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        if client is None:
            raise TypeError("Excel client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated create contract."""
        return defs.CREATE_WORKSHEET_DEFINITION

    def idempotency_key(self, call_id: CallID, _: CreateWorksheetInput) -> IdempotencyKey:
        """Use the stable call ID to identify dispatch checkpoints."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateWorksheetInput) -> MutationAttempt[CreateWorksheetOutput]:
        """Check the worksheet name before each allowed send."""
        operation = "createWorksheet"
        try:
            _check_location(input.drive_id, input.workbook_id)
            _check_worksheet(input.name)
            if _WORKSHEET_ID.fullmatch(input.name):
                raise ValueError("worksheet name cannot be an ID")
            input.name.encode()
        except (ValueError, UnicodeError):
            return _sheet_branch("defect", FailureKind.VALIDATION, "workbook or worksheet name is invalid")
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _sheet_branch(
                "defect", FailureKind.LOCAL_DEFECT, "worksheet dispatch checkpoint is invalid"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _sheet_retry(FailureKind.LOCAL_DEFECT, "worksheet dispatch checkpoint could not be read")
        prior = decision.prior_send_upper_bound
        try:
            credential = await self.client.resolve_credentials(call)
        except Exception:
            if prior:
                return _sheet_retry(FailureKind.AUTHENTICATION, "connection credentials are unavailable")
            return _sheet_branch(
                "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        base = workbook_url(input.drive_id, input.workbook_id) + "/worksheets"
        response, outcome = await _read(
            self.client,
            call,
            credential,
            operation,
            "GET",
            base + "/" + path_escape(input.name) + _SHEET_FIELDS,
            oversized_branch="invalidResponse",
        )
        if outcome is not None and outcome[0] != "notFound":
            if prior and outcome[1] is not None:
                return MutationAttempt.retry(outcome[1])
            return _mutation_outcome(outcome, CreateWorksheetOutput())
        if outcome is None:
            assert response is not None
            try:
                _named_sheet(response.body, input.name)
            except (ValueError, UnicodeError):
                if prior:
                    return _sheet_retry(FailureKind.PROTOCOL, "provider returned invalid worksheet metadata")
                return _sheet_branch(
                    "invalidResponse",
                    FailureKind.PROTOCOL,
                    "provider returned invalid worksheet metadata",
                    _receipt(self.client, call, response),
                )
            if not prior:
                return _sheet_branch("nameConflict", FailureKind.CONFLICT, "worksheet name already exists")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(
                CreateWorksheetOutput(),
                _failure(
                    operation,
                    FailureKind.TRANSPORT,
                    "worksheet creation could not be confirmed after the send cap",
                ),
                Receipt(),
            )
        if response and response.credential:
            credential = response.credential
        try:
            written = await fence.dispatch(partial(self._send_sheet, call, credential, base, input.name))
        except (
            CheckpointError,
            DispatchNotAllowedError,
            GraphTransportError,
            InsufficientAttemptTimeError,
            TimeoutError,
        ):
            return _sheet_retry(FailureKind.TRANSPORT, "worksheet send outcome is unknown")
        return await self._classify_write(call, input.name, written, fence, prior)

    async def _send_sheet(
        self, call: Call, credential: Credentials, base: str, name: str, _deadline: datetime
    ) -> GraphResponse:
        return await self.client.request(
            call, credential, "POST", base + "/add", compact_json({"name": name})
        )

    async def _classify_write(
        self, call: Call, name: str, result: GraphResponse, fence: Fence, prior: int
    ) -> MutationAttempt[CreateWorksheetOutput]:
        received = _receipt(self.client, call, result)
        if result.status == 201:
            try:
                if result.is_body_too_large:
                    raise ValueError("oversized worksheet metadata")
                sheet = _named_sheet(result.body, name)
            except (ValueError, UnicodeError):
                return _sheet_retry(FailureKind.PROTOCOL, "worksheet response is invalid")
            return MutationAttempt.branch_result("created", CreateWorksheetOutput(sheet), received)
        tokens = _tokens(result.body)
        kind = _status_kind(result.status, tokens)
        pre_accept_rejection = result.status in (429, 503)
        if not pre_accept_rejection and (
            prior
            or _error_class(result.status, tokens) == "retry"
            or not tokens
            or result.status not in _DEFINITE_REFUSAL_STATUSES
        ):
            return _sheet_retry(kind, "worksheet creation outcome is unknown")
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _sheet_retry(
                FailureKind.AVAILABILITY, "worksheet rejection checkpoint could not be recorded"
            )
        if pre_accept_rejection:
            return _sheet_retry(
                kind,
                "provider temporarily rejected worksheet creation",
                _retry_after(result, self.client.now()),
            )
        return _sheet_branch("providerRejected", kind, "provider rejected worksheet creation", received)


def _find_row(
    response: GraphResponse,
    received: Receipt,
    columns: tuple[str, ...],
    selected: int,
    input: FindTableRowInput,
    max_cells: int,
) -> QueryAttempt[FindTableRowOutput]:
    operation = "findTableRow"
    empty = FindTableRowOutput(TableRow(values={}))
    try:
        _, row_count, column_count, values, _ = _decode_range(response.body, False)
        if row_count * column_count > max_cells:
            raise LookupError("table exceeds the configured cell limit")
        if column_count != len(columns):
            raise ValueError("table column count changed")
        cell_rows = [[float(cell) if type(cell) in (int, float) else cell for cell in row] for row in values]
        if any(type(cell) is float and not math.isfinite(cell) for row in cell_rows for cell in row):
            raise ValueError("Excel cell number is out of range")
    except LookupError:
        return _query_branch(
            operation,
            "tooLarge",
            empty,
            FailureKind.RESPONSE_TOO_LARGE,
            "table exceeds the configured cell limit",
            received,
        )
    except (OverflowError, ValueError):
        return _query_branch(
            operation,
            "invalidResponse",
            empty,
            FailureKind.PROTOCOL,
            "provider returned invalid table rows",
            received,
        )
    key = _key_identity(input.value)
    for index, row in enumerate(cell_rows):
        if _key_identity(row[selected]) == key:
            result = TableRow(index, dict(zip(columns, row, strict=True)))
            return QueryAttempt.branch_result("found", FindTableRowOutput(result), received)
    return _query_branch(
        operation,
        "notFound",
        empty,
        FailureKind.NOT_FOUND,
        "table has no row with that column value",
        received,
    )


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("provider JSON must be an object")
    return value


def _records(document: dict[str, object]) -> list[object]:
    value = document.get("value")
    if not isinstance(value, list):
        raise ValueError("provider list is missing")
    return value


def _text(document: dict[str, object], field: str) -> str:
    value = document.get(field)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("provider text field is invalid")
    return value


def _worksheet(record: object) -> Worksheet:
    wire = _object(record)
    position = wire.get("position")
    if position is None:
        position = 0
    if type(position) is not int:
        raise ValueError("worksheet position is invalid")
    return Worksheet(_text(wire, "id"), _text(wire, "name"), position, _text(wire, "visibility"))


def _named_sheet(body: bytes, name: str) -> Worksheet:
    sheet = _worksheet(json.loads(body))
    if not sheet.id or sheet.name != name:
        raise ValueError("worksheet identity is invalid")
    return sheet


def _workbooks(body: bytes, drive_id: str) -> ListWorkbooksOutput:
    document = _object(json.loads(body))
    items = []
    for record in _records(document):
        wire = _object(record)
        identifier = _text(wire, "id")
        name = _text(wire, "name")
        parent = _object(wire.get("parentReference"))
        if not _DRIVE_ID.fullmatch(identifier) or not name or _text(parent, "driveId") != drive_id:
            raise ValueError("workbook identity is invalid")
        if wire.get("file") is not None and name.lower().endswith(".xlsx"):
            items.append(WorkbookItem(identifier, name, drive_id))
    link = _text(document, "@odata.nextLink")
    token = ""
    if link:
        target = urlsplit(link)
        tokens = parse_qs(target.query, keep_blank_values=True).get("$skiptoken", ())
        if (
            target.scheme != "https"
            or target.netloc != "graph.microsoft.com"
            or (unquote(target.path) != f"/v1.0/drives/{drive_id}" + _WORKBOOK_SEARCH)
            or not tokens
            or not tokens[0]
        ):
            raise ValueError("workbook continuation is invalid")
        token = tokens[0]
    return ListWorkbooksOutput(tuple(items), token)


def _query_branch(
    operation: str,
    branch: str,
    value: _Output,
    kind: FailureKind,
    message: str,
    received: Receipt | None = None,
) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(
        branch, value, received or Receipt(), _failure(operation, kind, message)
    )


def _sheet_branch(
    branch: str,
    kind: FailureKind,
    message: str,
    received: Receipt | None = None,
) -> MutationAttempt[CreateWorksheetOutput]:
    return MutationAttempt.branch_result(
        branch, CreateWorksheetOutput(), received or Receipt(), _failure("createWorksheet", kind, message)
    )


def _sheet_retry(kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[CreateWorksheetOutput]:
    return MutationAttempt.retry(_failure("createWorksheet", kind, message), delay)
