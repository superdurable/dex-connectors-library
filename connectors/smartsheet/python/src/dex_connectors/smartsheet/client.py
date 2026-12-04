# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Smartsheet HTTP requests and Go-compatible read classification."""

import json
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import TYPE_CHECKING, Any, TypeVar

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
from ._generated.definitions import (
    GET_SHEET_DEFINITION as GET_SHEET_DEFINITION,
)
from ._generated.definitions import (
    GET_SHEET_OPERATION_ID as GET_SHEET_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_SHEETS_DEFINITION as LIST_SHEETS_DEFINITION,
)
from ._generated.definitions import (
    LIST_SHEETS_OPERATION_ID as LIST_SHEETS_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from .models import GetSheetInput, ListSheetsInput, Sheet, SheetColumn, SheetPage, SheetRow, SheetSummary

if TYPE_CHECKING:
    from .mutations import (
        AddColumnOperation,
        AddRowOperation,
        CreateFolderInFolderOperation,
        CreateFolderInWorkspaceOperation,
        CreateSheetInFolderOperation,
        CreateSheetInWorkspaceOperation,
        CreateWorkspaceOperation,
        DeleteColumnOperation,
        DeleteFolderOperation,
        DeleteRowOperation,
        DeleteSheetOperation,
        DeleteWorkspaceOperation,
        UpdateColumnOperation,
        UpdateFolderOperation,
        UpdateRowOperation,
        UpdateSheetOperation,
        UpdateWorkspaceOperation,
    )
    from .queries import (
        GetColumnOperation,
        GetFolderOperation,
        GetRowOperation,
        GetWorkspaceOperation,
        ListColumnsOperation,
        ListWorkspacesOperation,
    )

_DEFAULT_BASE_URL = "https://api.smartsheet.com/2.0"
_DEFAULT_TIMEOUT_SECONDS = 30
_DEFAULT_MAX_RESPONSE_BYTES = 4_194_304

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Smartsheet configuration is required")
        if credentials is None:
            raise ValueError("Smartsheet credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Smartsheet timeout and max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_sheets(self) -> "ListSheetsOperation":
        """Bind the sheet page Query to this client."""
        return ListSheetsOperation(self)

    def get_sheet(self) -> "GetSheetOperation":
        """Bind the sheet lookup Query to this client."""
        return GetSheetOperation(self)

    def get_row(self) -> "GetRowOperation":
        """Bind the getRow Query to this client."""
        from .queries import GetRowOperation

        return GetRowOperation(self)

    def list_columns(self) -> "ListColumnsOperation":
        """Bind the listColumns Query to this client."""
        from .queries import ListColumnsOperation

        return ListColumnsOperation(self)

    def get_column(self) -> "GetColumnOperation":
        """Bind the getColumn Query to this client."""
        from .queries import GetColumnOperation

        return GetColumnOperation(self)

    def get_folder(self) -> "GetFolderOperation":
        """Bind the getFolder Query to this client."""
        from .queries import GetFolderOperation

        return GetFolderOperation(self)

    def list_workspaces(self) -> "ListWorkspacesOperation":
        """Bind the listWorkspaces Query to this client."""
        from .queries import ListWorkspacesOperation

        return ListWorkspacesOperation(self)

    def get_workspace(self) -> "GetWorkspaceOperation":
        """Bind the getWorkspace Query to this client."""
        from .queries import GetWorkspaceOperation

        return GetWorkspaceOperation(self)

    def add_row(self) -> "AddRowOperation":
        """Bind the addRow Mutation to this client."""
        from .mutations import AddRowOperation

        return AddRowOperation(self)

    def update_row(self) -> "UpdateRowOperation":
        """Bind the updateRow Mutation to this client."""
        from .mutations import UpdateRowOperation

        return UpdateRowOperation(self)

    def delete_row(self) -> "DeleteRowOperation":
        """Bind the deleteRow Mutation to this client."""
        from .mutations import DeleteRowOperation

        return DeleteRowOperation(self)

    def create_sheet_in_workspace(self) -> "CreateSheetInWorkspaceOperation":
        """Bind the createSheetInWorkspace Mutation to this client."""
        from .mutations import CreateSheetInWorkspaceOperation

        return CreateSheetInWorkspaceOperation(self)

    def create_sheet_in_folder(self) -> "CreateSheetInFolderOperation":
        """Bind the createSheetInFolder Mutation to this client."""
        from .mutations import CreateSheetInFolderOperation

        return CreateSheetInFolderOperation(self)

    def update_sheet(self) -> "UpdateSheetOperation":
        """Bind the updateSheet Mutation to this client."""
        from .mutations import UpdateSheetOperation

        return UpdateSheetOperation(self)

    def delete_sheet(self) -> "DeleteSheetOperation":
        """Bind the deleteSheet Mutation to this client."""
        from .mutations import DeleteSheetOperation

        return DeleteSheetOperation(self)

    def add_column(self) -> "AddColumnOperation":
        """Bind the addColumn Mutation to this client."""
        from .mutations import AddColumnOperation

        return AddColumnOperation(self)

    def update_column(self) -> "UpdateColumnOperation":
        """Bind the updateColumn Mutation to this client."""
        from .mutations import UpdateColumnOperation

        return UpdateColumnOperation(self)

    def delete_column(self) -> "DeleteColumnOperation":
        """Bind the deleteColumn Mutation to this client."""
        from .mutations import DeleteColumnOperation

        return DeleteColumnOperation(self)

    def create_folder_in_workspace(self) -> "CreateFolderInWorkspaceOperation":
        """Bind the createFolderInWorkspace Mutation to this client."""
        from .mutations import CreateFolderInWorkspaceOperation

        return CreateFolderInWorkspaceOperation(self)

    def create_folder_in_folder(self) -> "CreateFolderInFolderOperation":
        """Bind the createFolderInFolder Mutation to this client."""
        from .mutations import CreateFolderInFolderOperation

        return CreateFolderInFolderOperation(self)

    def update_folder(self) -> "UpdateFolderOperation":
        """Bind the updateFolder Mutation to this client."""
        from .mutations import UpdateFolderOperation

        return UpdateFolderOperation(self)

    def delete_folder(self) -> "DeleteFolderOperation":
        """Bind the deleteFolder Mutation to this client."""
        from .mutations import DeleteFolderOperation

        return DeleteFolderOperation(self)

    def create_workspace(self) -> "CreateWorkspaceOperation":
        """Bind the createWorkspace Mutation to this client."""
        from .mutations import CreateWorkspaceOperation

        return CreateWorkspaceOperation(self)

    def update_workspace(self) -> "UpdateWorkspaceOperation":
        """Bind the updateWorkspace Mutation to this client."""
        from .mutations import UpdateWorkspaceOperation

        return UpdateWorkspaceOperation(self)

    def delete_workspace(self) -> "DeleteWorkspaceOperation":
        """Bind the deleteWorkspace Mutation to this client."""
        from .mutations import DeleteWorkspaceOperation

        return DeleteWorkspaceOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def invoke_get(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        success: str,
        not_found: str,
        decode: Callable[[Any], Output],
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go invokeGet helper."""
        response = await self._request(call, "GET", path, read_error_body=False)
        if response.error in ("credential", "invalid_credential"):
            message = (
                "connection credentials are unavailable"
                if response.error == "credential"
                else "connection credentials are invalid"
            )
            return _failed(operation, DEFECT, empty, FailureKind.AUTHENTICATION, message)
        if response.error == "build":
            return _failed(operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "request cannot be built")
        if response.error == "request":
            return _retry(operation, FailureKind.AVAILABILITY, "provider request failed", 0)
        status = response.status
        if status == 429:
            return _retry(operation, FailureKind.RATE_LIMIT, "provider rate limit", response.retry_after)
        if status in (408, 409) or status >= 500:
            return _retry(
                operation, FailureKind.AVAILABILITY, "provider temporarily unavailable", response.retry_after
            )
        if status == 404 and not_found != PROVIDER_REJECTED:
            return _failed(
                operation, not_found, empty, FailureKind.NOT_FOUND, "provider resource was not found"
            )
        if status == 401:
            return _failed(
                operation,
                PROVIDER_REJECTED,
                empty,
                FailureKind.AUTHENTICATION,
                "provider rejected the API key",
            )
        if status == 403:
            return _failed(
                operation, PROVIDER_REJECTED, empty, FailureKind.AUTHORIZATION, "provider denied the request"
            )
        if status != 200:
            return _failed(
                operation,
                PROVIDER_REJECTED,
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"provider rejected HTTP {status}",
            )
        if response.error == "too_large":
            return _failed(
                operation,
                INVALID_RESPONSE,
                empty,
                FailureKind.RESPONSE_TOO_LARGE,
                "provider response exceeded configured limit",
            )
        if response.error:
            return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
        try:
            value = decode(_parse_provider_json(response.body))
        except (ValueError, TypeError, RecursionError):
            return _failed(
                operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "provider returned unusable JSON"
            )
        return QueryAttempt.branch_result(success, value, Receipt())

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: Any = None,
        *,
        read_error_body: bool = True,
    ) -> _Exchange:
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _Exchange(error="credential")
        key = credentials.api_key.reveal()
        if not key or not is_header_safe_credential(key):
            return _Exchange(error="invalid_credential")
        headers = {"Accept": "application/json", "Authorization": "Bearer " + key}
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, headers=headers, json=payload
            )
        except (httpx.HTTPError, ValueError):
            return _Exchange(error="build")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _Exchange(error="request")
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status != 200 and not read_error_body:
                return _Exchange(status=status, retry_after=delay)
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=status, retry_after=delay, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=status, retry_after=delay, error="interrupted")
            return _Exchange(status, body, delay)
        finally:
            await response.aclose()


class ListSheetsOperation:
    """Read one page of Smartsheet sheets."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Smartsheet client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_SHEETS_DEFINITION

    async def invoke(self, call: Call, input: ListSheetsInput) -> QueryAttempt[SheetPage]:
        """Validate the page, read once, then select a branch or safe retry."""
        operation = LIST_SHEETS_OPERATION_ID
        if (
            not isinstance(input, ListSheetsInput)
            or type(input.page) is not int
            or type(input.page_size) is not int
            or input.page < 0
            or not 0 <= input.page_size <= 1000
        ):
            return _failed(
                operation, DEFECT, SheetPage(), FailureKind.VALIDATION, "page or pageSize is invalid"
            )
        path = f"/sheets?page={max(input.page, 1)}&pageSize={input.page_size or 100}"
        return await self.client.invoke_get(
            call, operation, path, SheetPage(), LISTED, PROVIDER_REJECTED, _decode_sheet_page
        )


class GetSheetOperation:
    """Read one Smartsheet sheet with its columns and rows."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Smartsheet client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_SHEET_DEFINITION

    async def invoke(self, call: Call, input: GetSheetInput) -> QueryAttempt[Sheet]:
        """Validate the sheet ID, read once, then select a branch or safe retry."""
        operation = GET_SHEET_OPERATION_ID
        if not isinstance(input, GetSheetInput) or type(input.sheet_id) is not int or input.sheet_id <= 0:
            return _failed(operation, DEFECT, Sheet(), FailureKind.VALIDATION, "sheetId must be positive")
        return await self.client.invoke_get(
            call, operation, f"/sheets/{input.sheet_id}", Sheet(), FOUND, NOT_FOUND, _decode_sheet
        )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_sheet_page(document: Any) -> SheetPage:
    if not isinstance(document, dict) or not isinstance(document.get("data"), list):
        raise ValueError
    page = SheetPage(
        tuple(
            SheetSummary(_integer(item, "id"), _string(item, "name"))
            for item in map(_object, document["data"])
        ),
        _integer(document, "pageNumber"),
        _integer(document, "totalCount"),
    )
    if page.page_number < 1 or page.total_count < 0:
        raise ValueError
    return page


def _decode_sheet(document: Any) -> Sheet:
    document = _object(document)
    columns = document.get("columns")
    rows = document.get("rows")
    if not isinstance(columns, list) or not isinstance(rows, list):
        raise ValueError
    sheet = Sheet(
        _integer(document, "id"),
        _string(document, "name"),
        tuple(
            SheetColumn(_integer(column, "id"), _string(column, "title")) for column in map(_object, columns)
        ),
        tuple(_decode_row(row) for row in map(_object, rows)),
    )
    if sheet.id <= 0 or not sheet.name:
        raise ValueError
    return sheet


def _decode_row(row: dict[str, Any]) -> SheetRow:
    cells = row.get("cells")
    if cells is None:
        cells = []
    if not isinstance(cells, list):
        raise ValueError
    return SheetRow(_integer(row, "id"), tuple(cells))


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError
    return value


def _integer(document: dict[str, Any], name: str) -> int:
    value = document.get(name)
    if value is None:
        return 0
    if type(value) is not int:
        raise ValueError
    return value


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _parse_provider_json(body: bytes) -> Any:
    return json.loads(body.decode("utf-8", errors="replace"), parse_constant=_reject_non_json_number)


def _reject_non_json_number(_: str) -> None:
    raise ValueError("provider returned a non-JSON number")


Config.__doc__ = "Smartsheet HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Smartsheet API access token, resolved anew for every provider attempt."
