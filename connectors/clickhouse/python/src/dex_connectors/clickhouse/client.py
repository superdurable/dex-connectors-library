# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded ClickHouse metadata queries with Go-compatible outcomes."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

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
from ._generated.definitions import LIST_COLUMNS_DEFINITION, LIST_DATABASES_DEFINITION, LIST_TABLES_DEFINITION
from .models import (
    Column,
    ColumnsPage,
    DatabasesPage,
    ListColumnsInput,
    ListDatabasesInput,
    ListTablesInput,
    TablesPage,
)

_LIST_TABLES_SQL = (
    "SELECT name FROM system.tables WHERE database = {database:String} ORDER BY name LIMIT 101 FORMAT JSON"
)


_LIST_DATABASES_SQL = "SELECT name FROM system.databases ORDER BY name LIMIT 101 FORMAT JSON"
_LIST_COLUMNS_SQL = (
    "SELECT name, type FROM system.columns WHERE database = {database:String} AND table = {table:String} "
    "ORDER BY position LIMIT 101 FORMAT JSON"
)
Page = TypeVar("Page")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _valid_database(database: object) -> bool:
    if not isinstance(database, str) or not database or database.strip() != database:
        return False
    try:
        byte_count = len(database.encode("utf-8"))
    except UnicodeEncodeError:
        return False
    return byte_count <= 128 and all(
        ord(character) >= 0x20 and ord(character) != 0x7F for character in database
    )


def _metadata_rows(body: bytes) -> list[dict[str, Any]]:
    # Go decodes struct field names case insensitively and uses zero for absent or null rows.
    raw = json.loads(body.decode("utf-8", errors="replace"), object_pairs_hook=_metadata_fields)
    if not isinstance(raw, dict) or not isinstance(raw.get("data"), list):
        raise ValueError("missing ClickHouse metadata page")
    data: list[dict[str, Any]] = raw["data"]
    rows = raw.get("rows")
    if rows is None:
        rows = 0
    if type(rows) is not int or len(data) != rows or len(data) > 101:
        raise ValueError("inconsistent ClickHouse metadata page")
    if any(
        not isinstance(row, dict) or not isinstance(row.get("name"), str) or not row["name"] for row in data
    ):
        raise ValueError("missing metadata name")
    return data


def _metadata_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    return {name.lower(): value for name, value in pairs}


def _decode_columns(body: bytes, input: ListColumnsInput) -> ColumnsPage:
    rows = _metadata_rows(body)
    if any(not isinstance(row.get("type"), str) or not row["type"] for row in rows):
        raise ValueError("missing column type")
    return ColumnsPage(
        input.database,
        input.table,
        tuple(Column(row["name"], row["type"]) for row in rows[:100]),
        len(rows) > 100,
    )


def _decode_databases(body: bytes) -> DatabasesPage:
    rows = _metadata_rows(body)
    return DatabasesPage(tuple(row["name"] for row in rows[:100]), len(rows) > 100)


def _decode_tables(body: bytes, database: str) -> TablesPage:
    rows = _metadata_rows(body)
    return TablesPage(database, tuple(row["name"] for row in rows[:100]), len(rows) > 100)


class Client:
    """Resolve database credentials per call and query ClickHouse system metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("ClickHouse configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("ClickHouse request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_tables(self) -> ListTablesOperation:
        """Bind the listTables Query to this client."""
        return ListTablesOperation(self)

    def list_databases(self) -> ListDatabasesOperation:
        """Bind the first page of database names."""
        return ListDatabasesOperation(self)

    def list_columns(self) -> ListColumnsOperation:
        """Bind the ordered column definitions for one table."""
        return ListColumnsOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, query: str, parameters: dict[str, str]) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            username = credential.username
            password = credential.password.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(username) or not is_header_safe_credential(password):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + "/?" + urlencode({"query": query, **parameters}),
                headers={
                    "Accept": "application/json",
                    "X-ClickHouse-User": username,
                    "X-ClickHouse-Key": password,
                },
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


def _metadata_attempt(
    exchange: _Exchange, operation: str, empty: Page, decode: Callable[[bytes], Page]
) -> QueryAttempt[Page]:
    def failure(kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "clickhouse", operation, message)

    def terminal(branch: str, kind: FailureKind, message: str) -> QueryAttempt[Page]:
        return QueryAttempt.branch_result(branch, empty, Receipt(), failure(kind, message))

    if exchange.error == "credential":
        return terminal(
            "defect", FailureKind.AUTHENTICATION, "ClickHouse credentials are unavailable or invalid"
        )
    if exchange.error == "request":
        return QueryAttempt.retry(failure(FailureKind.TRANSPORT, "ClickHouse request failed"), 0)
    if exchange.status == 429:
        return QueryAttempt.retry(
            failure(FailureKind.RATE_LIMIT, "ClickHouse rate limited the request"), exchange.retry_after
        )
    if exchange.status == 408 or exchange.status >= 500:
        return QueryAttempt.retry(
            failure(FailureKind.AVAILABILITY, "ClickHouse is temporarily unavailable"), exchange.retry_after
        )
    if exchange.status != 200:
        return terminal(
            "providerRejected", FailureKind.PROVIDER_REJECTION, f"ClickHouse rejected HTTP {exchange.status}"
        )
    if exchange.error == "too_large":
        return terminal(
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "ClickHouse response exceeded the configured limit",
        )
    if exchange.error:
        delay = 0 if operation == "listTables" else exchange.retry_after
        return QueryAttempt.retry(
            failure(FailureKind.TRANSPORT, "ClickHouse response was interrupted"), delay
        )
    try:
        page = decode(exchange.body)
    except (ValueError, TypeError, RecursionError):
        return terminal("invalidResponse", FailureKind.PROTOCOL, "ClickHouse returned invalid metadata JSON")
    return QueryAttempt.branch_result("listed", page, Receipt())


class ListDatabasesOperation:
    """Read at most 100 databases from ClickHouse system metadata."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_DATABASES_DEFINITION

    async def invoke(self, call: Call, input: ListDatabasesInput) -> QueryAttempt[DatabasesPage]:
        """Read and validate one bounded metadata page."""
        exchange = await self.client._get(call, _LIST_DATABASES_SQL, {})
        return _metadata_attempt(exchange, "listDatabases", DatabasesPage(), _decode_databases)


class ListTablesOperation:
    """Read at most 100 tables from ClickHouse system metadata."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_TABLES_DEFINITION

    async def invoke(self, call: Call, input: ListTablesInput) -> QueryAttempt[TablesPage]:
        """Read and validate one bounded metadata page."""
        if not isinstance(input, ListTablesInput) or not _valid_database(input.database):
            failure = Failure(
                FailureKind.VALIDATION, "clickhouse", "listTables", "Invalid ClickHouse metadata identifier"
            )
            return QueryAttempt.branch_result("defect", TablesPage(), Receipt(), failure)
        exchange = await self.client._get(call, _LIST_TABLES_SQL, {"param_database": input.database})
        return _metadata_attempt(
            exchange, "listTables", TablesPage(), lambda body: _decode_tables(body, input.database)
        )


class ListColumnsOperation:
    """Read at most 100 columns from ClickHouse system metadata."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_COLUMNS_DEFINITION

    async def invoke(self, call: Call, input: ListColumnsInput) -> QueryAttempt[ColumnsPage]:
        """Read and validate one bounded metadata page."""
        if (
            not isinstance(input, ListColumnsInput)
            or not _valid_database(input.database)
            or not _valid_database(input.table)
        ):
            failure = Failure(
                FailureKind.VALIDATION, "clickhouse", "listColumns", "Invalid ClickHouse metadata identifier"
            )
            return QueryAttempt.branch_result("defect", ColumnsPage(), Receipt(), failure)
        exchange = await self.client._get(
            call, _LIST_COLUMNS_SQL, {"param_database": input.database, "param_table": input.table}
        )
        return _metadata_attempt(
            exchange, "listColumns", ColumnsPage(), lambda body: _decode_columns(body, input)
        )
