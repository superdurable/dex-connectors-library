# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""taosdata provider transport and Go-compatible Query decisions."""

import json
import re
from datetime import UTC, datetime
from typing import Any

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
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import LIST_DATABASES_DEFINITION
from ._generated.models import DatabaseMetadata
from .models import ListDatabasesInput, ListDatabasesOutput


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[ListDatabasesOutput]:
    return QueryAttempt.branch_result(
        branch, ListDatabasesOutput(), Receipt(), Failure(kind, "taosdata", "listDatabases", message)
    )


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[ListDatabasesOutput]:
    return QueryAttempt.retry(Failure(kind, "taosdata", "listDatabases", message), delay)


def _valid_cloud_origin(origin: str) -> bool:
    host = origin.removeprefix("https://")
    return (
        host != origin
        and len(host) <= 253
        and host.endswith((".cloud.tdengine.com", ".cloud.taosdata.com"))
        and all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in host.split("."))
    )


def _is_wire_integer(value: object) -> bool:
    return type(value) is int and -(1 << 63) <= value < (1 << 63)


def _is_matrix(value: object) -> bool:
    return isinstance(value, list) and all(row is None or isinstance(row, list) for row in value)


class Client:
    """Resolve credentials per listDatabases request and own a redirect-safe HTTP client."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("taosdata configuration and credentials are required")
        if config.timeout_seconds <= 0 or not 0 < config.max_response_bytes <= 16 << 20:
            raise ValueError("taosdata timeout or response limit is invalid")
        self.config = config
        self.credentials = credentials
        self.max_response_bytes = config.max_response_bytes
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_databases(self) -> "ListDatabasesOperation":
        """Bind the listDatabases Query to this client."""
        return ListDatabasesOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client if this client created it."""
        if self._owns_client:
            await self.http_client.aclose()


class ListDatabasesOperation:
    """Perform the listDatabases read and return bounded provider data."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("taosdata client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Go-derived Query identity."""
        return LIST_DATABASES_DEFINITION

    async def invoke(self, call: Call, input: ListDatabasesInput) -> QueryAttempt[ListDatabasesOutput]:
        """Classify transport and provider outcomes without exposing secrets."""
        try:
            credentials = await self.client.credentials.resolve(call)
            request = self._build_request(input, credentials)
        except (ValueError, LookupError, OSError, httpx.HTTPError):
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "connection credentials or request are invalid"
            )
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return _retry(FailureKind.AVAILABILITY, "taosdata request failed")
        return await self._process_response(response, input, credentials)

    async def _process_response(
        self, response: httpx.Response, input: ListDatabasesInput, credentials: Credentials
    ) -> QueryAttempt[ListDatabasesOutput]:
        try:
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            status = response.status_code
            if status == 429:
                return _retry(FailureKind.AVAILABILITY, "taosdata rate limited the request", delay)
            if status == 408 or status >= 500:
                return _retry(FailureKind.AVAILABILITY, "taosdata is temporarily unavailable", delay)
            try:
                body = await read_bounded_body(response, self.client.max_response_bytes)
            except BodyTooLargeError:
                return _branch(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "taosdata response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _retry(FailureKind.AVAILABILITY, "taosdata response was interrupted")
        finally:
            await response.aclose()
        if status != 200:
            kind = (
                FailureKind.AUTHENTICATION
                if status == 401
                else FailureKind.AUTHORIZATION
                if status == 403
                else FailureKind.PROVIDER_REJECTION
            )
            return _branch("providerRejected", kind, f"taosdata rejected request with HTTP {status}")
        try:
            document: Any = json.loads(body.decode("utf-8", errors="replace"))
        except (ValueError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "taosdata returned invalid JSON")
        return self._decode(document, credentials)

    def _build_request(self, input: ListDatabasesInput, credentials: Credentials) -> httpx.Request:
        cloud_url = credentials.cloud_url.reveal()
        token = credentials.cloud_token.reveal()
        if not _valid_cloud_origin(cloud_url) or not re.fullmatch(r"[!-~]{1,1024}", token):
            raise ValueError("invalid token")
        return self.client.http_client.build_request(
            "POST",
            cloud_url + "/rest/sql",
            params={"token": token},
            content="select name, ntables, status from information_schema.ins_databases;",
            headers={"Content-Type": "text/plain"},
        )

    def _decode(self, document: Any, credentials: Credentials) -> QueryAttempt[ListDatabasesOutput]:
        if not isinstance(document, dict):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "invalid metadata response")
        fields = {key.lower(): value for key, value in document.items() if value is not None}
        code, count = fields.get("code", 0), fields.get("rows", 0)
        columns, rows = fields.get("column_meta", []), fields.get("data", [])
        if not (
            _is_wire_integer(code)
            and _is_wire_integer(count)
            and isinstance(fields.get("desc", ""), str)
            and _is_matrix(columns)
            and _is_matrix(rows)
        ):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "invalid metadata response")
        if code:
            return _branch("providerRejected", FailureKind.PROVIDER_REJECTION, "metadata query rejected")
        if (
            len(columns) != 3
            or [column[0] if column else None for column in columns] != ["name", "ntables", "status"]
            or count != len(rows)
        ):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "invalid metadata columns")
        secrets = (credentials.cloud_url.reveal(), credentials.cloud_token.reveal())
        databases = []
        for row in rows:
            if (
                not isinstance(row, list)
                or len(row) != 3
                or not isinstance(row[0], str)
                or not row[0]
                or (row[1] is not None and (not _is_wire_integer(row[1]) or row[1] < 0))
                or not isinstance(row[2], str)
                or not row[2]
            ):
                return _branch("invalidResponse", FailureKind.PROTOCOL, "invalid metadata row")
            name = re.sub(r"[\ud800-\udfff]", "\ufffd", row[0])
            status = re.sub(r"[\ud800-\udfff]", "\ufffd", row[2])
            if (
                len(name.encode()) > 256
                or len(status.encode()) > 64
                or any(secret in name or secret in status for secret in secrets)
            ):
                return _branch("invalidResponse", FailureKind.PROTOCOL, "invalid database metadata")
            databases.append(DatabaseMetadata(name=name, table_count=row[1] or 0, status=status))
        return QueryAttempt.branch_result(
            "listed", ListDatabasesOutput(databases=tuple(databases)), Receipt()
        )
