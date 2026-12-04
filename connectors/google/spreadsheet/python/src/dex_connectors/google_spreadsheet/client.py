# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Google Sheets HTTP client; OAuth refresh is manifest-generated."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Final
from urllib.parse import quote, urlsplit

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.pollingtrigger import MAXIMUM_CHANGES_PER_PAGE
from dex_connectors.sdk.projectconfig import (
    ConnectionNotSelectedError,
    CredentialBrokerRejectedError,
    ObjectNotFoundError,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    new_provider_http_client,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from .query_values import encode_query_values

if TYPE_CHECKING:
    from .document_operations import (
        AppendRowOperation,
        ClearValuesOperation,
        CreateSheetOperation,
        CreateSpreadsheetOperation,
        DeleteSheetOperation,
        DeleteSpreadsheetOperation,
        GetSpreadsheetOperation,
        UpdateRowOperation,
    )
    from .operations import FindRowOperation, GetValuesOperation, UpsertRowOperation

_PATH_SAFE = "-._~$&+=:@"
# Resolve failures that only reconnection repairs; any other resolve failure is transient.
TERMINAL_CREDENTIAL_ERRORS = (
    ReauthorizationRequiredError,
    ObjectNotFoundError,
    ConnectionNotSelectedError,
    CredentialBrokerRejectedError,
)


def is_terminal_credential_error(error: BaseException) -> bool:
    """Report a resolve failure that only reconnection repairs, including malformed stored material."""
    # The generated connection module imports this module, so import it lazily.
    from ._generated.connection import is_credential_material_error

    return isinstance(error, TERMINAL_CREDENTIAL_ERRORS) or is_credential_material_error(error)


MAXIMUM_ROW_ADDED_POLL_PAGE_SIZE: Final = MAXIMUM_CHANGES_PER_PAGE
"""The largest `Config.poll_page_size`, which keeps one rowAdded poll page within the poll kit's bound."""


def escape_path(value: str) -> str:
    """Escape a single path segment with Go url.PathEscape's safe set."""
    return quote(value, safe=_PATH_SAFE)


def encode_query(values: Mapping[str, str | Sequence[str]]) -> str:
    """Encode sorted query values like Go url.Values.Encode."""
    return encode_query_values(values)


@dataclass(frozen=True, slots=True)
class ProviderResponse:
    """Status and bounded body from one Google Sheets exchange."""

    status: int = 0
    headers: httpx.Headers = field(default_factory=httpx.Headers)
    body: bytes = b""
    too_large: bool = False


class RequestError(Exception):
    """Classified transport or local request failure without secret details."""

    def __init__(self, kind: FailureKind, message: str, *, not_sent: bool = False, status: int = 0) -> None:
        super().__init__(message)
        self.kind = kind
        self.not_sent = not_sent
        # The HTTP status when the response headers arrived before the body failed; otherwise 0.
        self.status = status


class Client:
    """Send Google Sheets requests using a call-time credential provider."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Google Sheets configuration and credential provider are required")
        defaults = Config()
        config = Config(
            drive_base_url=config.drive_base_url or defaults.drive_base_url,
            endpoint=config.endpoint or defaults.endpoint,
            max_response_bytes=config.max_response_bytes or defaults.max_response_bytes,
            max_rows=config.max_rows or defaults.max_rows,
            poll_interval_seconds=config.poll_interval_seconds or defaults.poll_interval_seconds,
            poll_page_size=config.poll_page_size or defaults.poll_page_size,
        )
        endpoint = urlsplit(config.endpoint)
        if not endpoint.scheme or not endpoint.hostname:
            raise ValueError("Google Sheets endpoint must be absolute")
        if endpoint.scheme != "https" and endpoint.hostname not in ("localhost", "127.0.0.1"):
            raise ValueError("Google Sheets endpoint must use HTTPS")
        if config.max_response_bytes < 1 or config.max_rows < 2:
            raise ValueError("Google Sheets response and row limits must be positive")
        if config.poll_interval_seconds < 1:
            raise ValueError("Google Sheets pollInterval must be at least one second")
        if not 1 <= config.poll_page_size <= MAXIMUM_ROW_ADDED_POLL_PAGE_SIZE:
            raise ValueError(
                f"Google Sheets pollPageSize must be from 1 to {MAXIMUM_ROW_ADDED_POLL_PAGE_SIZE}"
            )
        self.config = config
        self.endpoint = config.endpoint.rstrip("/")
        self.drive_base_url = validate_base_url(config.drive_base_url).rstrip("/")
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(25)
        self.now = now or (lambda: datetime.now(UTC))

    def get_values(self) -> GetValuesOperation:
        """Return the bounded range Query."""
        from .operations import GetValuesOperation

        return GetValuesOperation(self)

    def find_row(self) -> FindRowOperation:
        """Return the stable-key row Query."""
        from .operations import FindRowOperation

        return FindRowOperation(self)

    def upsert_row(self) -> UpsertRowOperation:
        """Return the fenced row Mutation."""
        from .operations import UpsertRowOperation

        return UpsertRowOperation(self)

    def get_spreadsheet(self) -> GetSpreadsheetOperation:
        """Read the title and tab identities of a spreadsheet."""
        from .document_operations import GetSpreadsheetOperation

        return GetSpreadsheetOperation(self)

    def create_spreadsheet(self) -> CreateSpreadsheetOperation:
        """Create a spreadsheet with the supplied title."""
        from .document_operations import CreateSpreadsheetOperation

        return CreateSpreadsheetOperation(self)

    def delete_spreadsheet(self) -> DeleteSpreadsheetOperation:
        """Delete an app-accessible spreadsheet."""
        from .document_operations import DeleteSpreadsheetOperation

        return DeleteSpreadsheetOperation(self)

    def create_sheet(self) -> CreateSheetOperation:
        """Create a tab with a stable numeric identity."""
        from .document_operations import CreateSheetOperation

        return CreateSheetOperation(self)

    def delete_sheet(self) -> DeleteSheetOperation:
        """Delete a tab by its stable numeric identity."""
        from .document_operations import DeleteSheetOperation

        return DeleteSheetOperation(self)

    def clear_values(self) -> ClearValuesOperation:
        """Clear the cell values in one spreadsheet range."""
        from .document_operations import ClearValuesOperation

        return ClearValuesOperation(self)

    def append_row(self) -> AppendRowOperation:
        """Append a row of raw cell values."""
        from .document_operations import AppendRowOperation

        return AppendRowOperation(self)

    def update_row(self) -> UpdateRowOperation:
        """Replace cell values at a known row position."""
        from .document_operations import UpdateRowOperation

        return UpdateRowOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider transport."""
        await self.http_client.aclose()

    async def resolve(self, call: Call, operation: str) -> tuple[Credentials | None, Failure | None, bool]:
        """Resolve generated OAuth credentials and classify terminal revocation."""
        terminal = False
        try:
            credential = await self.credentials.resolve(call)
        except Exception as error:
            terminal = is_terminal_credential_error(error)
        else:
            if isinstance(credential, Credentials) and credential.access_token.reveal():
                return credential, None, False
            # Resolved material that fails local checks is terminal.
            terminal = True
        kind = FailureKind.AUTHENTICATION if terminal else FailureKind.AVAILABILITY
        message = (
            "connection credentials are unavailable; reconnect the connection"
            if terminal
            else "credential resolution is temporarily unavailable"
        )
        return None, failure(operation, kind, message), terminal

    async def refresh_after_rejection(
        self, call: Call, rejected: Credentials
    ) -> tuple[Credentials | None, bool]:
        """Use the generated source's rejection refresh; return whether reauthorization is needed."""
        if not hasattr(self.credentials, "resolve_after_rejection"):
            return None, True
        try:
            credential = await self.credentials.resolve_after_rejection(call)
            if (
                not credential.access_token.reveal()
                or credential.access_token.reveal() == rejected.access_token.reveal()
            ):
                return None, True
            return credential, False
        except Exception as error:
            return None, is_terminal_credential_error(error)

    async def request(
        self,
        call: Call,
        credential: Credentials,
        method: str,
        spreadsheet_id: str,
        suffix: str,
        query: Mapping[str, str | Sequence[str]],
        payload: Mapping[str, object] | None = None,
        *,
        refresh: bool = True,
        write: bool = False,
        observed_statuses: list[int] | None = None,
    ) -> tuple[ProviderResponse, Credentials]:
        """Send one request, with one rejection refresh only for repeatable reads.

        `observed_statuses` receives each response status as its headers arrive, so a
        caller whose wait is cancelled during the body read still knows Google answered.
        """
        target = f"{self.endpoint}/spreadsheets/{escape_path(spreadsheet_id)}{suffix}"
        return await self._request_url(
            call,
            credential,
            method,
            target,
            query,
            payload,
            refresh=refresh,
            write=write,
            observed_statuses=observed_statuses,
        )

    async def _request_url(
        self,
        call: Call,
        credential: Credentials,
        method: str,
        target: str,
        query: Mapping[str, str | Sequence[str]],
        payload: Mapping[str, object] | None = None,
        *,
        refresh: bool = True,
        write: bool = False,
        observed_statuses: list[int] | None = None,
    ) -> tuple[ProviderResponse, Credentials]:
        if query:
            target += "?" + encode_query(query)
        for attempt in range(2 if refresh else 1):
            headers = {"Authorization": f"Bearer {credential.access_token.reveal()}"}
            if payload is not None:
                headers["Content-Type"] = "application/json"
            if write:
                headers["X-Idempotency-Key"] = str(call.idempotency_key)
            try:
                encoded = (
                    json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
                    if payload is not None
                    else None
                )
                request = self.http_client.build_request(method, target, headers=headers, content=encoded)
            except Exception as error:
                raise RequestError(
                    FailureKind.LOCAL_DEFECT, "provider request could not be built", not_sent=True
                ) from error
            try:
                response, trace = await send_traced(self.http_client, request)
                status, response_headers = response.status_code, response.headers
                if observed_statuses is not None:
                    observed_statuses.append(status)
                try:
                    body = await read_bounded_body(response, self.config.max_response_bytes)
                    result = ProviderResponse(status, response_headers, body)
                except BodyTooLargeError:
                    result = ProviderResponse(status, response_headers, too_large=True)
            except ProviderTransportError as error:
                raise RequestError(
                    FailureKind.TRANSPORT,
                    "provider request failed",
                    not_sent=error.provably_not_sent,
                    status=error.status_code or 0,
                ) from error
            if (
                result.status == 401
                and not result.too_large
                and attempt == 0
                and refresh
                and hasattr(self.credentials, "resolve_after_rejection")
            ):
                replacement, _ = await self.refresh_after_rejection(call, credential)
                if replacement is not None:
                    credential = replacement
                    continue
            return result, credential
        raise RequestError(FailureKind.LOCAL_DEFECT, "authenticated request retry was exhausted")

    def receipt(self, call: Call, response: ProviderResponse | None = None, object_id: str = "") -> Receipt:
        """Capture provider IDs without storing response bodies or credentials."""
        headers = response.headers if response is not None else httpx.Headers()
        request_id = headers.get("X-Goog-Request-Id") or headers.get("X-Request-Id", "")
        return Receipt(
            call.id, "google-sheets", self.now().astimezone(UTC), call.idempotency_key, object_id, request_id
        )


def failure(operation: str, kind: FailureKind, message: str) -> Failure:
    """Build a secret-safe Google Sheets failure."""
    return Failure(kind, "google-sheets", operation, message)
