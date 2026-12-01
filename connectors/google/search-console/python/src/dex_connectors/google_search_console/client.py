# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Google Search Console HTTP transport and OAuth credential resolution."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import httpx
from dex_connectors.sdk import Call, CredentialProvider, ReauthorizationRequiredError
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
    from .operations import ListSitesOperation
    from .reads import (
        GetSitemapOperation,
        GetSiteOperation,
        InspectURLOperation,
        ListSitemapsOperation,
        QuerySearchAnalyticsOperation,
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
    """Resolve Google Search Console OAuth credentials per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Google Search Console configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Google Search Console request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.inspection_base_url = validate_base_url(config.inspection_base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def list_sites(self) -> ListSitesOperation:
        """Bind the accessible properties Query."""
        from .operations import ListSitesOperation

        return ListSitesOperation(self)

    def get_site(self) -> GetSiteOperation:
        """Get the permission level for one property."""
        from .reads import GetSiteOperation

        return GetSiteOperation(self)

    def query_search_analytics(self) -> QuerySearchAnalyticsOperation:
        """Read grouped search performance for an inclusive date range."""
        from .reads import QuerySearchAnalyticsOperation

        return QuerySearchAnalyticsOperation(self)

    def list_sitemaps(self) -> ListSitemapsOperation:
        """List submitted sitemaps for a property."""
        from .reads import ListSitemapsOperation

        return ListSitemapsOperation(self)

    def get_sitemap(self) -> GetSitemapOperation:
        """Read the processing status of one submitted sitemap."""
        from .reads import GetSitemapOperation

        return GetSitemapOperation(self)

    def inspect_url(self) -> InspectURLOperation:
        """Read the indexed status of one URL."""
        from .reads import InspectURLOperation

        return InspectURLOperation(self)

    async def aclose(self) -> None:
        """Close the transport after Worker shutdown."""
        await self.http_client.aclose()

    async def resolve_token(self, call: Call) -> tuple[str, str]:
        """Return a header-safe bearer token or a safe failure class."""
        secrets, error = await self._resolve_material(call)
        return (secrets[0] if secrets else ""), error

    async def _resolve_material(self, call: Call) -> tuple[tuple[str, ...], str]:
        try:
            credentials = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return (), "credential"
        except (ValueError, LookupError, OSError):
            return (), "refresh"
        token = credentials.access_token.reveal()
        if not is_header_safe_credential(token):
            return (), "credential"
        return tuple(
            secret
            for secret in (
                token,
                credentials.oauth_client_secret.reveal(),
                credentials.refresh_token.reveal(),
            )
            if secret
        ), ""

    async def request(
        self,
        call: Call,
        method: str,
        path: str,
        *,
        token: str | None = None,
        inspection: bool = False,
        payload: dict[str, Any] | None = None,
    ) -> Exchange:
        """Send one bounded HTTP request without returning provider error text."""
        if token is None:
            secrets, error = await self._resolve_material(call)
            if error:
                return Exchange(error=error)
            token = secrets[0]
        else:
            secrets = (token,)
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer " + token,
            "User-Agent": "Dex Connector (https://superdurable.io)",
        }
        if payload is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method,
                (self.inspection_base_url if inspection else self.base_url) + path,
                headers=headers,
                content=(
                    json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
                    if payload is not None
                    else None
                ),
            )
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError as error:
            return Exchange(error="request", request_sent=not error.provably_not_sent)
        except (httpx.HTTPError, ValueError):
            return Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                read_error = ""
            except BodyTooLargeError:
                body, read_error = b"", "too_large"
            except ProviderTransportError:
                body, read_error = b"", "read"
            if _contains_credential(body, secrets):
                return Exchange(response.status_code, b"", retry_after, "credential", True)
            return Exchange(response.status_code, body, retry_after, read_error, True)
        finally:
            await response.aclose()


def _contains_credential(body: bytes, secrets: tuple[str, ...]) -> bool:
    if any(secret.encode() in body for secret in secrets):
        return True
    if b"\\" not in body:
        return False
    try:
        document = json.loads(body)
    except (ValueError, RecursionError):
        return False
    pending = [document]
    while pending:
        value = pending.pop()
        if isinstance(value, str) and any(secret in value for secret in secrets):
            return True
        if isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, dict):
            pending.extend(value.values())
    return False
