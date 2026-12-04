# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated, bounded Asana HTTP client and secret-safe classifications."""

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
from dex_connectors.sdk.providerhttp import (
    MAX_ERROR_BODY_BYTES,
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

# Keeps taskChanged polls from spending the Asana user's per-minute request quota.
_MINIMUM_POLL_SECONDS = 5

if TYPE_CHECKING:
    from .operations import (
        AddCommentOperation,
        CreateTaskOperation,
        GetTaskOperation,
        ListTasksOperation,
        UpdateTaskOperation,
    )


@dataclass(frozen=True, slots=True)
class Exchange:
    """One provider attempt with dispatch evidence and a bounded response."""

    status: int = 0
    headers: httpx.Headers = field(default_factory=httpx.Headers)
    body: bytes = b""
    error: str = ""
    is_body_too_large: bool = False
    has_body_read_failed: bool = False
    reflects_secret: bool = False


class Client:
    """Resolve a personal token per call and send one request per exchange.

    ``poll_interval_seconds`` is the taskChanged Trigger's delay between polls of one
    binding; zero selects 30 seconds and anything else must be at least 5 seconds,
    or construction raises ValueError. A supplied HTTP client remains caller-owned;
    close a connector-owned client with ``aclose`` after the Worker stops.
    """

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Asana configuration and credential source are required")
        self.endpoint = validate_base_url(config.endpoint or Config().endpoint)
        self.max_response_bytes = config.max_response_bytes or Config().max_response_bytes
        if isinstance(self.max_response_bytes, bool) or self.max_response_bytes < 1:
            raise ValueError("Asana maxResponseBytes must be positive")
        self.poll_interval_seconds = config.poll_interval_seconds or Config().poll_interval_seconds
        if isinstance(self.poll_interval_seconds, bool) or self.poll_interval_seconds < _MINIMUM_POLL_SECONDS:
            raise ValueError("Asana pollInterval must be at least 5s")
        self._credentials = credentials
        self._http_client = http_client or new_provider_http_client(20)
        self._owns_http_client = http_client is None
        self._now = now or (lambda: datetime.now(UTC))

    def list_tasks(self) -> "ListTasksOperation":
        """Bind the task page Query to this connection."""
        from .operations import ListTasksOperation

        return ListTasksOperation(self)

    def get_task(self) -> "GetTaskOperation":
        """Bind the task detail Query to this connection."""
        from .operations import GetTaskOperation

        return GetTaskOperation(self)

    def create_task(self) -> "CreateTaskOperation":
        """Bind the single-dispatch task creation Mutation."""
        from .operations import CreateTaskOperation

        return CreateTaskOperation(self)

    def update_task(self) -> "UpdateTaskOperation":
        """Bind the repeatable absolute task update Mutation."""
        from .operations import UpdateTaskOperation

        return UpdateTaskOperation(self)

    def add_comment(self) -> "AddCommentOperation":
        """Bind the single-dispatch comment Mutation."""
        from .operations import AddCommentOperation

        return AddCommentOperation(self)

    async def aclose(self) -> None:
        """Close only the provider client created by this connector."""
        if self._owns_http_client:
            await self._http_client.aclose()

    async def token(self, call: Call) -> str | None:
        """Resolve and validate a secret without storing it in Flow state."""
        token, _ = await self.token_or_failure(call, "")
        return token

    async def token_or_failure(self, call: Call, operation: str) -> tuple[str | None, Failure | None]:
        """Resolve and validate a secret, or return why it is unavailable.

        A terminal failure, such as a missing connection or one that needs reauthorization, has kind
        AUTHENTICATION; a transient one, such as a store or credential broker read, has kind
        AVAILABILITY.
        """
        terminal = failure(
            operation, FailureKind.AUTHENTICATION, "Asana connection credentials are unavailable"
        )
        try:
            credentials = await self._credentials.resolve(call)
        except Exception as error:
            if is_terminal_credential_error(error):
                return None, terminal
            return None, failure(
                operation,
                FailureKind.AVAILABILITY,
                "Asana connection credentials could not be read, so nothing was sent",
            )
        if not isinstance(credentials, Credentials):
            return None, terminal
        token = credentials.access_token.reveal()
        return (token, None) if is_header_safe_credential(token) else (None, terminal)

    async def exchange(
        self,
        call: Call,
        token: str,
        method: str,
        path: str,
        query: Mapping[str, str] | None = None,
        payload: object | None = None,
        observed_statuses: list[int] | None = None,
    ) -> Exchange:
        """Send one JSON request without redirects and bound the complete body.

        ``observed_statuses`` receives the HTTP status once headers arrive, before the body is read.
        """
        target = self.endpoint + path
        if query:
            target += "?" + str(httpx.QueryParams(sorted(query.items())))
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        body = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            try:
                body = json.dumps(payload, separators=(",", ":"), allow_nan=False).encode()
            except (TypeError, ValueError):
                return Exchange(error="notBuilt")
        try:
            request = self._http_client.build_request(method, target, headers=headers, content=body)
        except (httpx.HTTPError, ValueError):
            return Exchange(error="notBuilt")
        try:
            response, _ = await send_traced(self._http_client, request)
        except ProviderTransportError as error:
            return Exchange(error="beforeSend" if error.provably_not_sent else "afterSend")
        if observed_statuses is not None:
            observed_statuses.append(response.status_code)
        limit = self.max_response_bytes if 200 <= response.status_code < 300 else MAX_ERROR_BODY_BYTES
        try:
            contents = await read_bounded_body(response, limit)
        except BodyTooLargeError:
            return Exchange(status=response.status_code, headers=response.headers, is_body_too_large=True)
        except ProviderTransportError:
            return Exchange(status=response.status_code, headers=response.headers, has_body_read_failed=True)
        return Exchange(
            status=response.status_code,
            headers=response.headers,
            body=b"" if token.encode() in contents else contents,
            reflects_secret=token.encode() in contents,
        )

    def now(self) -> datetime:
        """Return the current time from the client's clock, timezone-aware."""
        return self._now()

    def receipt(self, call: Call, object_id: str = "") -> Receipt:
        """Record only a stable Call identity and optional Asana object ID."""
        return Receipt(call.id, "asana", self._now().astimezone(UTC), call.idempotency_key, object_id)

    def retry_after(self, exchange: Exchange) -> float:
        """Read a bounded provider Retry-After hint."""
        return parse_retry_after(exchange.headers.get("Retry-After", ""), self._now())


def is_terminal_credential_error(error: BaseException) -> bool:
    """Report a credential resolution failure that no retry fixes; every other error is transient."""
    # Imported here because the generated connection module imports this module.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def failure(operation: str, kind: FailureKind, message: str) -> Failure:
    """Build a persistable failure without provider response text."""
    return Failure(kind, "asana", operation, message)


def rejection(operation: str, subject: str, status: int) -> Failure:
    """Classify a conclusive rejection by HTTP status alone."""
    kind = {
        400: FailureKind.VALIDATION,
        401: FailureKind.AUTHENTICATION,
        402: FailureKind.AUTHORIZATION,
        403: FailureKind.AUTHORIZATION,
        404: FailureKind.NOT_FOUND,
        409: FailureKind.CONFLICT,
    }.get(status, FailureKind.PROVIDER_REJECTION)
    return failure(operation, kind, f"Asana rejected the {subject} with HTTP {status}")


def response_envelope(exchange: Exchange) -> dict[str, Any]:
    """Read the case-insensitive top-level fields of an Asana response."""
    try:
        parsed = json.loads(exchange.body)
    except (ValueError, UnicodeDecodeError) as error:
        raise ValueError("response has no data object") from error
    if not isinstance(parsed, dict):
        raise ValueError("response has no data object")
    return {name.lower(): value for name, value in parsed.items()}


def data_object(exchange: Exchange) -> dict[str, Any]:
    """Decode the required Asana resource object."""
    data = response_envelope(exchange).get("data")
    if not isinstance(data, dict):
        raise ValueError("response has no data object")
    return {name.lower(): value for name, value in data.items()}
