# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Hootsuite HTTP transport and OAuth credential resolution."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import httpx
from dex_connectors.sdk import Call, CredentialProvider, ReauthorizationRequiredError
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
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

if TYPE_CHECKING:
    from .operations import (
        DeleteMessageOperation,
        GetMessageOperation,
        ListScheduledPostsOperation,
        ListSocialProfilesOperation,
        SchedulePostOperation,
    )


@dataclass(frozen=True, slots=True)
class Exchange:
    """One provider response or transport failure with send evidence."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    request_sent: bool = False


class Client:
    """Resolve Hootsuite OAuth credentials per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Hootsuite configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Hootsuite request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def get_message(self) -> GetMessageOperation:
        """Bind the outbound message Query."""
        from .operations import GetMessageOperation

        return GetMessageOperation(self)

    def delete_message(self) -> DeleteMessageOperation:
        """Bind the outbound message deletion Mutation."""
        from .operations import DeleteMessageOperation

        return DeleteMessageOperation(self)

    def list_social_profiles(self) -> ListSocialProfilesOperation:
        """Bind the social profile Query."""
        from .operations import ListSocialProfilesOperation

        return ListSocialProfilesOperation(self)

    def list_scheduled_posts(self) -> ListScheduledPostsOperation:
        """Bind the scheduled message Query."""
        from .operations import ListScheduledPostsOperation

        return ListScheduledPostsOperation(self)

    def schedule_post(self) -> SchedulePostOperation:
        """Bind the scheduled message Mutation."""
        from .operations import SchedulePostOperation

        return SchedulePostOperation(self)

    async def aclose(self) -> None:
        """Close the transport after Worker shutdown."""
        await self.http_client.aclose()

    async def resolve_token(self, call: Call) -> tuple[str, str]:
        """Return a header-safe bearer token or a safe failure class, as resolve_write_token does."""
        return await self.resolve_write_token(call)

    async def resolve_write_token(self, call: Call) -> tuple[str, str]:
        """Return a header-safe bearer token for a write, or a safe failure class.

        ``credential`` means a revoked, missing, unselected, broker-refused, or malformed
        credential that only reconnecting fixes; ``refresh`` means any other read failure,
        which may succeed on a later attempt.
        """
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            return "", "credential" if _is_terminal_credential_error(error) else "refresh"
        try:
            return _header_safe_token(credentials)
        except (ValueError, AttributeError):
            return "", "credential"

    async def request(
        self,
        call: Call,
        method: str,
        path: str,
        *,
        token: str | None = None,
        payload: dict[str, Any] | None = None,
        observed_statuses: list[int] | None = None,
    ) -> Exchange:
        """Send one bounded HTTP request without returning provider error text.

        ``observed_statuses`` receives the status once headers arrive, before the body is read.
        """
        if token is None:
            token, error = await self.resolve_token(call)
            if error:
                return Exchange(error=error)
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer " + token,
            "User-Agent": "Dex Connector (https://superdurable.io)",
        }
        if payload is not None:
            headers["Content-Type"] = "application/json;charset=utf-8"
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers=headers,
                content=(
                    json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
                    if payload is not None
                    else None
                ),
            )
        except (httpx.HTTPError, ValueError):
            return Exchange(error="request")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError as error:
            return Exchange(error="request", request_sent=not error.provably_not_sent)
        except httpx.HTTPError:
            # Only a transport failure carries no-send evidence, so this request may have been sent.
            return Exchange(error="request", request_sent=True)
        if observed_statuses is not None:
            observed_statuses.append(response.status_code)
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                read_error = ""
            except BodyTooLargeError:
                body, read_error = b"", "too_large"
            except ProviderTransportError:
                body, read_error = b"", "read"
            if token.encode() in body:
                return Exchange(response.status_code, b"", retry_after, "credential", True)
            return Exchange(response.status_code, body, retry_after, read_error, True)
        finally:
            await response.aclose()


# Only reconnecting the connection fixes these credential failures; any other one is transient.
_TERMINAL_CREDENTIAL_ERRORS = (
    ReauthorizationRequiredError,
    ObjectNotFoundError,
    ConnectionNotSelectedError,
    CredentialBrokerRejectedError,
)


def _is_terminal_credential_error(error: BaseException) -> bool:
    """Report a credential failure only reconnecting fixes, including malformed stored material."""
    # The generated connection module imports this module, so import it lazily.
    from ._generated.connection import is_credential_material_error

    return isinstance(error, _TERMINAL_CREDENTIAL_ERRORS) or is_credential_material_error(error)


def _header_safe_token(credentials: Credentials) -> tuple[str, str]:
    token = credentials.access_token.reveal()
    if not is_header_safe_credential(token):
        return "", "credential"
    return token, ""
