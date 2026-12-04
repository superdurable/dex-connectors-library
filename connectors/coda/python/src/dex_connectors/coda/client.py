# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Coda provider reads and Go-compatible branch classification."""

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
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
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import GET_DOC_DEFINITION as GET_DOC_DEFINITION
from ._generated.definitions import (
    GET_ROW_DEFINITION as GET_ROW_DEFINITION,
)
from ._generated.definitions import (
    GET_ROW_OPERATION_ID as GET_ROW_OPERATION_ID,
)
from ._generated.definitions import GET_TABLE_DEFINITION as GET_TABLE_DEFINITION
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import LIST_COLUMNS_DEFINITION as LIST_COLUMNS_DEFINITION
from ._generated.definitions import LIST_DOCS_DEFINITION as LIST_DOCS_DEFINITION
from ._generated.definitions import (
    LIST_ROWS_DEFINITION as LIST_ROWS_DEFINITION,
)
from ._generated.definitions import (
    LIST_ROWS_OPERATION_ID as LIST_ROWS_OPERATION_ID,
)
from ._generated.definitions import LIST_TABLES_DEFINITION as LIST_TABLES_DEFINITION
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from .models import (
    Column,
    ColumnsPage,
    Doc,
    DocsPage,
    GetDocInput,
    GetRowInput,
    GetRowOutput,
    GetTableInput,
    ListColumnsInput,
    ListDocsInput,
    ListRowsInput,
    ListRowsOutput,
    ListTablesInput,
    Table,
    TablesPage,
)

_IDENTIFIER = re.compile(r"[A-Za-z0-9_-]+")
_DEFAULT_BASE_URL = "https://coda.io/apis/v1"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2097152
_STATUS_KINDS = {
    401: FailureKind.AUTHENTICATION,
    403: FailureKind.AUTHORIZATION,
    400: FailureKind.VALIDATION,
    422: FailureKind.VALIDATION,
}

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A terminal or retry attempt whose empty value the calling operation supplies."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("coda configuration is required")
        if credentials is None:
            raise ValueError("coda credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("coda timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL).rstrip("/")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_rows(self) -> "ListRowsOperation":
        """Bind the listRows Query to this client."""
        return ListRowsOperation(self)

    def get_row(self) -> "GetRowOperation":
        """Bind the getRow Query to this client."""
        return GetRowOperation(self)

    def list_docs(self) -> "ListDocsOperation":
        """Bind the listDocs Query to this client."""
        return ListDocsOperation(self)

    def get_doc(self) -> "GetDocOperation":
        """Bind the getDoc Query to this client."""
        return GetDocOperation(self)

    def list_tables(self) -> "ListTablesOperation":
        """Bind the listTables Query to this client."""
        return ListTablesOperation(self)

    def get_table(self) -> "GetTableOperation":
        """Bind the getTable Query to this client."""
        return GetTableOperation(self)

    def list_columns(self) -> "ListColumnsOperation":
        """Bind the listColumns Query to this client."""
        return ListColumnsOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def send(
        self, call: Call, operation: str, path: str, query: dict[str, str], has_not_found: bool
    ) -> Any:
        """Send one GET and classify it exactly like the Go send helper.

        Returns the decoded JSON document on success, or an _Outcome.
        """
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _outcome(
                DEFECT, operation, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        token = credentials.api_token.reveal()
        if not token or not is_header_safe_credential(token):
            return _outcome(DEFECT, operation, FailureKind.AUTHENTICATION, "connection credential is invalid")
        address = self.base_url + path
        if query:
            address += "?" + urlencode(sorted(query.items()))
        try:
            request = self.http_client.build_request(
                "GET",
                address,
                headers={
                    "Accept": "application/json",
                    "User-Agent": "superdurable-coda/0.1",
                    "Authorization": "Bearer " + token,
                },
            )
        except (httpx.HTTPError, ValueError):
            return _outcome(DEFECT, operation, FailureKind.LOCAL_DEFECT, "request could not be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _outcome("", operation, FailureKind.AVAILABILITY, "provider request failed", is_retry=True)
        try:
            status = response.status_code
            if status in (408, 409, 429) or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                return _outcome("", operation, kind, "provider is temporarily unavailable", True, retry_after)
            if status == 404 and has_not_found:
                return _outcome(NOT_FOUND, operation, FailureKind.NOT_FOUND, "resource was not found")
            if status != 200:
                kind = _STATUS_KINDS.get(status, FailureKind.PROVIDER_REJECTION)
                return _outcome(
                    PROVIDER_REJECTED, operation, kind, f"provider rejected the request with HTTP {status}"
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _outcome(
                    INVALID_RESPONSE,
                    operation,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _outcome(
                    "",
                    operation,
                    FailureKind.AVAILABILITY,
                    "provider response was interrupted",
                    is_retry=True,
                )
            try:
                document = json.loads(body, parse_constant=_invalid_number)
                if _contains_access_token(body, token):
                    return _outcome(
                        DEFECT,
                        operation,
                        FailureKind.AUTHENTICATION,
                        "provider returned the connection credential",
                    )
                return document
            except (ValueError, RecursionError):
                return _outcome(
                    INVALID_RESPONSE, operation, FailureKind.PROTOCOL, "provider returned malformed JSON"
                )
        finally:
            await response.aclose()


class ListRowsOperation:
    """List one page of rows in a Coda table."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Coda client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_ROWS_DEFINITION

    async def invoke(self, call: Call, input: ListRowsInput) -> QueryAttempt[ListRowsOutput]:
        """Validate, read once, then select a branch or safe retry."""
        operation = "listRows"
        if not isinstance(input, ListRowsInput) or not (
            _is_id(input.doc_id)
            and _is_id(input.table_id)
            and type(input.limit) is int
            and 0 <= input.limit <= 500
            and isinstance(input.page_token, str)
        ):
            return _failed(
                operation, DEFECT, ListRowsOutput(), FailureKind.VALIDATION, "invalid doc, table, or limit"
            )
        query: dict[str, str] = {}
        if input.limit > 0:
            query["limit"] = str(input.limit)
        if input.page_token:
            query["pageToken"] = input.page_token
        response = await self.client.send(
            call, operation, f"/docs/{input.doc_id}/tables/{input.table_id}/rows", query, False
        )
        if isinstance(response, _Outcome):
            return response.with_empty(ListRowsOutput())
        if not has_response_shape(response, "items"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                ListRowsOutput(),
                FailureKind.PROTOCOL,
                "provider returned an incomplete response",
            )
        return QueryAttempt.branch_result("listed", ListRowsOutput(response), Receipt())


class GetRowOperation:
    """Get one row in a Coda table."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Coda client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_ROW_DEFINITION

    async def invoke(self, call: Call, input: GetRowInput) -> QueryAttempt[GetRowOutput]:
        """Validate, read once, then select a branch or safe retry."""
        operation = "getRow"
        if not isinstance(input, GetRowInput) or not (
            _is_id(input.doc_id) and _is_id(input.table_id) and _is_id(input.row_id)
        ):
            return _failed(
                operation,
                DEFECT,
                GetRowOutput(),
                FailureKind.VALIDATION,
                "doc, table, and row IDs are required",
            )
        query: dict[str, str] = {}
        response = await self.client.send(
            call, operation, f"/docs/{input.doc_id}/tables/{input.table_id}/rows/{input.row_id}", query, True
        )
        if isinstance(response, _Outcome):
            return response.with_empty(GetRowOutput())
        if not has_response_shape(response, "id"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                GetRowOutput(),
                FailureKind.PROTOCOL,
                "provider returned an incomplete response",
            )
        return QueryAttempt.branch_result("found", GetRowOutput(response), Receipt())


def has_response_shape(document: Any, key: str) -> bool:
    """Apply the Go hasResponseShape check to a decoded JSON document."""
    if key == "array":
        return isinstance(document, list)
    if not isinstance(document, dict) or document.get(key) is None:
        return False
    value = document[key]
    if key in ("items", "matches"):
        return isinstance(value, list)
    if key == "id":
        return isinstance(value, str) and value != ""
    if key == "sys":
        return isinstance(value, dict)
    return True


def _outcome(
    branch: str,
    operation: str,
    kind: FailureKind,
    message: str,
    is_retry: bool = False,
    retry_after_seconds: float = 0,
) -> _Outcome:
    return _Outcome(branch, Failure(kind, CONNECTOR_ID, operation, message), is_retry, retry_after_seconds)


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _is_id(value: object) -> bool:
    return isinstance(value, str) and _IDENTIFIER.fullmatch(value) is not None


Config.__doc__ = "Coda HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Coda API token, resolved anew for every provider attempt."


def _metadata_fields(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("missing metadata fields")
    return {name.lower(): field for name, field in value.items()}


def _metadata_identity(value: object) -> tuple[str, str]:
    fields = _metadata_fields(value)
    identifier, name = fields.get("id"), fields.get("name")
    if not isinstance(identifier, str) or not identifier or not isinstance(name, str) or not name:
        raise ValueError("missing metadata identity")
    return identifier, name


def _page_fields(value: object) -> tuple[list[Any], str]:
    fields = _metadata_fields(value)
    items = fields.get("items")
    token = fields.get("nextpagetoken")
    if not isinstance(items, list) or (token is not None and not isinstance(token, str)):
        raise ValueError("invalid metadata page")
    return items, token or ""


def _metadata_pagination(limit: int, token: str) -> dict[str, str]:
    if (
        type(limit) is not int
        or not 0 <= limit <= 500
        or not isinstance(token, str)
        or len(token.encode()) > 2048
    ):
        raise ValueError("limit or pageToken is invalid")
    query = {}
    if limit:
        query["limit"] = str(limit)
    if token:
        query["pageToken"] = token
    return query


class ListDocsOperation:
    """Read one page of doc metadata from Coda."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Coda client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition and retry policy."""
        return LIST_DOCS_DEFINITION

    async def invoke(self, call: Call, input: ListDocsInput) -> QueryAttempt[DocsPage]:
        """Validate the request and return the provider outcome."""
        operation = "listDocs"
        if not isinstance(input, ListDocsInput):
            return _failed(operation, DEFECT, DocsPage(), FailureKind.VALIDATION, "invalid listDocs input")
        try:
            query = _metadata_pagination(input.limit, input.page_token)
        except ValueError as error:
            return _failed(operation, DEFECT, DocsPage(), FailureKind.VALIDATION, str(error))
        response = await self.client.send(call, operation, "/docs", query, False)
        if isinstance(response, _Outcome):
            return response.with_empty(DocsPage())
        try:
            items, token = _page_fields(response)
            result = DocsPage(tuple(Doc(*_metadata_identity(item)) for item in items), token)
        except ValueError:
            return _failed(
                operation,
                INVALID_RESPONSE,
                DocsPage(),
                FailureKind.PROTOCOL,
                "provider returned incomplete metadata",
            )
        return QueryAttempt.branch_result(LISTED, result, Receipt())


class GetDocOperation:
    """Read one doc from Coda."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Coda client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition and retry policy."""
        return GET_DOC_DEFINITION

    async def invoke(self, call: Call, input: GetDocInput) -> QueryAttempt[Doc]:
        """Validate the request and return the provider outcome."""
        operation = "getDoc"
        if not isinstance(input, GetDocInput) or not _is_id(input.doc_id):
            return _failed(operation, DEFECT, Doc(), FailureKind.VALIDATION, "invalid getDoc input")
        response = await self.client.send(call, operation, f"/docs/{input.doc_id}", {}, True)
        if isinstance(response, _Outcome):
            return response.with_empty(Doc())
        try:
            result = Doc(*_metadata_identity(response))
        except ValueError:
            return _failed(
                operation,
                INVALID_RESPONSE,
                Doc(),
                FailureKind.PROTOCOL,
                "provider returned incomplete metadata",
            )
        return QueryAttempt.branch_result(FOUND, result, Receipt())


class ListTablesOperation:
    """Read one page of table metadata from Coda."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Coda client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition and retry policy."""
        return LIST_TABLES_DEFINITION

    async def invoke(self, call: Call, input: ListTablesInput) -> QueryAttempt[TablesPage]:
        """Validate the request and return the provider outcome."""
        operation = "listTables"
        if not isinstance(input, ListTablesInput) or not _is_id(input.doc_id):
            return _failed(
                operation, DEFECT, TablesPage(), FailureKind.VALIDATION, "invalid listTables input"
            )
        try:
            query = _metadata_pagination(input.limit, input.page_token)
        except ValueError as error:
            return _failed(operation, DEFECT, TablesPage(), FailureKind.VALIDATION, str(error))
        response = await self.client.send(call, operation, f"/docs/{input.doc_id}/tables", query, True)
        if isinstance(response, _Outcome):
            return response.with_empty(TablesPage())
        try:
            items, token = _page_fields(response)
            result = TablesPage(tuple(Table(*_metadata_identity(item)) for item in items), token)
        except ValueError:
            return _failed(
                operation,
                INVALID_RESPONSE,
                TablesPage(),
                FailureKind.PROTOCOL,
                "provider returned incomplete metadata",
            )
        return QueryAttempt.branch_result(LISTED, result, Receipt())


class GetTableOperation:
    """Read one table from Coda."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Coda client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition and retry policy."""
        return GET_TABLE_DEFINITION

    async def invoke(self, call: Call, input: GetTableInput) -> QueryAttempt[Table]:
        """Validate the request and return the provider outcome."""
        operation = "getTable"
        if not isinstance(input, GetTableInput) or not _is_id(input.doc_id) or not _is_id(input.table_id):
            return _failed(operation, DEFECT, Table(), FailureKind.VALIDATION, "invalid getTable input")
        response = await self.client.send(
            call, operation, f"/docs/{input.doc_id}/tables/{input.table_id}", {}, True
        )
        if isinstance(response, _Outcome):
            return response.with_empty(Table())
        try:
            result = Table(*_metadata_identity(response))
        except ValueError:
            return _failed(
                operation,
                INVALID_RESPONSE,
                Table(),
                FailureKind.PROTOCOL,
                "provider returned incomplete metadata",
            )
        return QueryAttempt.branch_result(FOUND, result, Receipt())


class ListColumnsOperation:
    """Read one page of column metadata from Coda."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Coda client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition and retry policy."""
        return LIST_COLUMNS_DEFINITION

    async def invoke(self, call: Call, input: ListColumnsInput) -> QueryAttempt[ColumnsPage]:
        """Validate the request and return the provider outcome."""
        operation = "listColumns"
        if not isinstance(input, ListColumnsInput) or not _is_id(input.doc_id) or not _is_id(input.table_id):
            return _failed(
                operation, DEFECT, ColumnsPage(), FailureKind.VALIDATION, "invalid listColumns input"
            )
        try:
            query = _metadata_pagination(input.limit, input.page_token)
        except ValueError as error:
            return _failed(operation, DEFECT, ColumnsPage(), FailureKind.VALIDATION, str(error))
        response = await self.client.send(
            call, operation, f"/docs/{input.doc_id}/tables/{input.table_id}/columns", query, True
        )
        if isinstance(response, _Outcome):
            return response.with_empty(ColumnsPage())
        try:
            items, token = _page_fields(response)
            result = ColumnsPage(tuple(Column(*_metadata_identity(item)) for item in items), token)
        except ValueError:
            return _failed(
                operation,
                INVALID_RESPONSE,
                ColumnsPage(),
                FailureKind.PROTOCOL,
                "provider returned incomplete metadata",
            )
        return QueryAttempt.branch_result(LISTED, result, Receipt())


def _contains_access_token(body: bytes, token: str) -> bool:
    if token.encode() in body:
        return True
    if b"\\" not in body:
        return False
    text = body.decode("utf-8", errors="replace")
    decoder = json.JSONDecoder()
    position = text.find('"')
    while position >= 0:
        try:
            field, end = decoder.raw_decode(text, position)
        except ValueError:
            return False
        if token in field:
            return True
        position = text.find('"', end)
    return False


def _invalid_number(value: str) -> None:
    raise ValueError("Coda returned a non-JSON number")
