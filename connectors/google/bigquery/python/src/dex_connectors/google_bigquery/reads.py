# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded BigQuery metadata, table rows, and query job reads."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Any, Never, TypeVar
from urllib.parse import quote, urlencode

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from ._generated import definitions
from .client import Client, Exchange
from .models import (
    BigQueryCell,
    BigQueryRow,
    Dataset,
    GetDatasetInput,
    GetQueryResultsInput,
    GetTableInput,
    ListTableRowsInput,
    ListTablesInput,
    QueryResultsPage,
    RunReadQueryInput,
    Table,
    TableField,
    TableRowsPage,
    TablesPage,
)

_Output = TypeVar("_Output")
_PROJECT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9:._~-]{0,255}")
_RESOURCE_ID = re.compile(r"[A-Za-z0-9_]+")
_LOCATION = re.compile(r"[A-Za-z0-9_-]{1,64}")
_SELECT = re.compile(r"SELECT[ \t\n\f\r]+", re.IGNORECASE | re.ASCII)
_GO_SPACE = (
    "\t\n\v\f\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


class GetDatasetOperation:
    """Read the identity and display name of one BigQuery dataset."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated dataset lookup Query contract."""
        return definitions.GET_DATASET_DEFINITION

    async def invoke(self, call: Call, input: GetDatasetInput) -> QueryAttempt[Dataset]:
        """Resolve one dataset scoped to a billing project."""
        operation = "getDataset"
        empty = Dataset()
        if not _valid_dataset(input.project_id, input.dataset_id):
            return _defect(operation, empty, "dataset identity is invalid")
        reply = await self.client.get(call, _dataset_path(input.project_id, input.dataset_id))
        return _read(operation, empty, reply, lambda body: ("found", _dataset(body, input)))


class ListTablesOperation:
    """Read one bounded page of tables in a BigQuery dataset."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated table listing Query contract."""
        return definitions.LIST_TABLES_DEFINITION

    async def invoke(self, call: Call, input: ListTablesInput) -> QueryAttempt[TablesPage]:
        """Project table identities and continuation cursor."""
        operation = "listTables"
        empty = TablesPage()
        if not _valid_dataset(input.project_id, input.dataset_id) or not _valid_page(
            input.max_results, input.page_token
        ):
            return _defect(operation, empty, "dataset or page input is invalid")
        limit = input.max_results or 100
        path = _dataset_path(input.project_id, input.dataset_id) + "/tables"
        reply = await self.client.get(call, _page_path(path, limit, input.page_token))
        return _read(operation, empty, reply, lambda body: ("listed", _tables(body, input, limit)))


class GetTableOperation:
    """Read one BigQuery table or view with its top-level schema."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated table lookup Query contract."""
        return definitions.GET_TABLE_DEFINITION

    async def invoke(self, call: Call, input: GetTableInput) -> QueryAttempt[Table]:
        """Read the metadata for the requested table ID."""
        operation = "getTable"
        empty = Table()
        if not _valid_table(input.project_id, input.dataset_id, input.table_id):
            return _defect(operation, empty, "table identity is invalid")
        reply = await self.client.get(call, _table_path(input.project_id, input.dataset_id, input.table_id))
        return _read(operation, empty, reply, lambda body: ("found", _table_metadata(body, input)))


class ListTableRowsOperation:
    """Read one bounded page of provider-encoded table cells."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated row listing Query contract."""
        return definitions.LIST_TABLE_ROWS_DEFINITION

    async def invoke(self, call: Call, input: ListTableRowsInput) -> QueryAttempt[TableRowsPage]:
        """Return ordered rows and cells plus a cursor when available."""
        operation = "listTableRows"
        empty = TableRowsPage()
        if not _valid_table(input.project_id, input.dataset_id, input.table_id) or not _valid_page(
            input.max_results, input.page_token
        ):
            return _defect(operation, empty, "table or page input is invalid")
        limit = input.max_results or 100
        path = _table_path(input.project_id, input.dataset_id, input.table_id) + "/data"
        reply = await self.client.get(call, _page_path(path, limit, input.page_token))
        return _read(operation, empty, reply, lambda body: ("listed", TableRowsPage(*_rows(body, limit))))


class RunReadQueryOperation:
    """Submit one bounded BigQuery GoogleSQL SELECT query."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated query submission contract."""
        return definitions.RUN_READ_QUERY_DEFINITION

    async def invoke(self, call: Call, input: RunReadQueryInput) -> QueryAttempt[QueryResultsPage]:
        """Return completed rows or the job identity needed for a later read."""
        operation = "runReadQuery"
        empty = QueryResultsPage()
        statement = input.query.strip(_GO_SPACE)
        if (
            not _PROJECT_ID.fullmatch(input.project_id)
            or not _valid_statement(statement)
            or type(input.maximum_bytes_billed) is not int
            or not 0 < input.maximum_bytes_billed < 2**63
            or not _valid_page(input.max_results, "")
            or not _valid_location(input.location)
        ):
            return _defect(operation, empty, "only one bounded SELECT statement is accepted")
        limit = input.max_results or 100
        payload: dict[str, str | int | bool] = {
            "query": statement,
            "useLegacySql": False,
            "maxResults": limit,
            "maximumBytesBilled": str(input.maximum_bytes_billed),
            "timeoutMs": 10000,
        }
        if input.location:
            payload["location"] = input.location
        reply = await self.client.post_query(call, _project_path(input.project_id) + "/queries", payload)
        return _read(
            operation, empty, reply, lambda body: _query_results(body, "", limit), has_not_found=False
        )


class GetQueryResultsOperation:
    """Read a BigQuery query job and one page of its results."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated query results contract."""
        return definitions.GET_QUERY_RESULTS_DEFINITION

    async def invoke(self, call: Call, input: GetQueryResultsInput) -> QueryAttempt[QueryResultsPage]:
        """Return a pending job or a completed page and its continuation cursor."""
        operation = "getQueryResults"
        empty = QueryResultsPage()
        if (
            not _PROJECT_ID.fullmatch(input.project_id)
            or not _valid_job(input.job_id)
            or not _valid_location(input.location)
            or not _valid_page(input.max_results, input.page_token)
        ):
            return _defect(operation, empty, "job or page input is invalid")
        limit = input.max_results or 100
        path = _project_path(input.project_id) + "/queries/" + _path_segment(input.job_id)
        reply = await self.client.get(call, _page_path(path, limit, input.page_token, input.location))
        return _read(operation, empty, reply, lambda body: _query_results(body, input.job_id, limit))


def _read(
    operation: str,
    empty: _Output,
    exchange: Exchange,
    parse: Callable[[Any], tuple[str, _Output]],
    *,
    has_not_found: bool = True,
) -> QueryAttempt[_Output]:
    if exchange.error == "credential":
        return _branch(
            operation, empty, "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable"
        )
    if exchange.error == "too_large":
        return _branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "BigQuery response exceeded the limit",
        )
    if exchange.error:
        return QueryAttempt.retry(
            Failure(FailureKind.TRANSPORT, "google-bigquery", operation, "BigQuery request failed")
        )
    if exchange.status in (408, 429) or exchange.status >= 500:
        kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
        return QueryAttempt.retry(
            Failure(kind, "google-bigquery", operation, "BigQuery asked to retry"), exchange.retry_after
        )
    if exchange.status == 404 and has_not_found:
        return _branch(operation, empty, "notFound", FailureKind.NOT_FOUND, "BigQuery resource was not found")
    if exchange.status != 200:
        return _branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"BigQuery rejected HTTP {exchange.status}",
        )
    try:
        branch, result = parse(json.loads(exchange.body, parse_constant=_reject_constant))
    except (ValueError, RecursionError):
        return _branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.PROTOCOL,
            "BigQuery returned invalid resource JSON",
        )
    return QueryAttempt.branch_result(branch, result, Receipt())


def _branch(
    operation: str, empty: _Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(
        branch, empty, Receipt(), Failure(kind, "google-bigquery", operation, message)
    )


def _defect(operation: str, empty: _Output, message: str) -> QueryAttempt[_Output]:
    return _branch(operation, empty, "defect", FailureKind.VALIDATION, message)


def _reject_constant(_: str) -> Never:
    raise ValueError("invalid JSON number")


def _valid_dataset(project_id: str, dataset_id: str) -> bool:
    return bool(_PROJECT_ID.fullmatch(project_id) and _RESOURCE_ID.fullmatch(dataset_id))


def _valid_table(project_id: str, dataset_id: str, table_id: str) -> bool:
    return _valid_dataset(project_id, dataset_id) and bool(_RESOURCE_ID.fullmatch(table_id))


def _utf8_size(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return -1


def _valid_page(limit: int, token: str) -> bool:
    return (
        type(limit) is int
        and 0 <= limit <= 100
        and 0 <= _utf8_size(token) <= 4096
        and "\r" not in token
        and "\n" not in token
    )


def _valid_location(location: str) -> bool:
    return not location or bool(_LOCATION.fullmatch(location))


def _valid_job(job: str) -> bool:
    return 0 < _utf8_size(job) <= 1024 and not any(char in job for char in "/\r\n")


def _valid_statement(statement: str) -> bool:
    return (
        bool(_SELECT.match(statement))
        and 0 < _utf8_size(statement) <= 100000
        and not any(fragment in statement for fragment in (";", "\x00", "--", "/*", "#"))
    )


def _path_segment(value: str) -> str:
    return quote(value, safe=":@&=+$")


def _project_path(project_id: str) -> str:
    return f"/bigquery/v2/projects/{_path_segment(project_id)}"


def _dataset_path(project_id: str, dataset_id: str) -> str:
    return f"{_project_path(project_id)}/datasets/{dataset_id}"


def _table_path(project_id: str, dataset_id: str, table_id: str) -> str:
    return f"{_dataset_path(project_id, dataset_id)}/tables/{table_id}"


def _page_path(path: str, limit: int, page_token: str, location: str = "") -> str:
    parameters = {"maxResults": str(limit)}
    if page_token:
        parameters["pageToken"] = page_token
    if location:
        parameters["location"] = location
    return path + "?" + urlencode(sorted(parameters.items()))


def _object(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    return value


def _text(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected text")
    return value


def _items(value: Any, maximum: int) -> list[Any]:
    if value is None:
        return []
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError("invalid page length")
    return value


def _dataset(body: Any, input: GetDatasetInput) -> Dataset:
    wire = _object(body)
    reference = _object(wire.get("datasetReference"))
    if reference.get("datasetId") != input.dataset_id or reference.get("projectId") != input.project_id:
        raise ValueError("incorrect dataset identity")
    return Dataset(input.dataset_id, input.project_id, _text(wire.get("friendlyName")))


def _table_identity(wire: dict[str, Any], project: str, dataset: str) -> str:
    reference = _object(wire.get("tableReference"))
    identity = _text(reference.get("tableId"))
    if (
        not _RESOURCE_ID.fullmatch(identity)
        or reference.get("datasetId") != dataset
        or reference.get("projectId") != project
    ):
        raise ValueError("incorrect table identity")
    return identity


def _tables(body: Any, input: ListTablesInput, limit: int) -> TablesPage:
    wire = _object(body)
    cursor = _text(wire.get("nextPageToken"))
    if not _valid_page(limit, cursor):
        raise ValueError("invalid page token")
    tables: list[Table] = []
    for entry in _items(wire.get("tables"), limit):
        item = _object(entry)
        identity = _table_identity(item, input.project_id, input.dataset_id)
        tables.append(
            Table(
                identity,
                input.dataset_id,
                input.project_id,
                _text(item.get("type")),
                _text(item.get("friendlyName")),
            )
        )
    return TablesPage(tuple(tables), cursor)


def _table_metadata(body: Any, input: GetTableInput) -> Table:
    wire = _object(body)
    identity = _table_identity(wire, input.project_id, input.dataset_id)
    table_type = _text(wire.get("type"))
    if identity != input.table_id or not table_type:
        raise ValueError("incorrect table metadata")
    fields: list[TableField] = []
    schema = _object(wire.get("schema"))
    for entry in _items(schema.get("fields"), 10000):
        field = _object(entry)
        name, field_type = _text(field.get("name")), _text(field.get("type"))
        if not name or not field_type:
            raise ValueError("invalid schema field")
        fields.append(TableField(name, field_type, _text(field.get("mode"))))
    return Table(
        identity,
        input.dataset_id,
        input.project_id,
        table_type,
        _text(wire.get("friendlyName")),
        tuple(fields),
    )


def _rows(body: Any, limit: int) -> tuple[tuple[BigQueryRow, ...], str]:
    wire = _object(body)
    cursor = _text(wire.get("pageToken"))
    if not _valid_page(limit, cursor):
        raise ValueError("invalid page token")
    rows: list[BigQueryRow] = []
    for row in _items(wire.get("rows"), limit):
        cells: list[BigQueryCell] = []
        for field in _items(_object(row).get("f"), 1000):
            cell = _object(field)
            if "v" not in cell:
                raise ValueError("cell value is missing")
            cells.append(BigQueryCell(cell["v"]))
        rows.append(BigQueryRow(tuple(cells)))
    return tuple(rows), cursor


def _query_results(body: Any, requested_id: str, limit: int) -> tuple[str, QueryResultsPage]:
    wire = _object(body)
    reference = _object(wire.get("jobReference"))
    job_id = _text(reference.get("jobId")) or requested_id
    complete = wire.get("jobComplete")
    if not _valid_job(job_id) or type(complete) is not bool:
        raise ValueError("invalid job result")
    rows, cursor = _rows(wire, limit)
    return (
        "completed" if complete else "pending",
        QueryResultsPage(
            job_id, _text(reference.get("location")), rows, cursor, _text(wire.get("totalRows"))
        ),
    )
