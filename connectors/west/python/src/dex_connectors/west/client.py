# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""West.cn reseller domain query."""

import hashlib
import json
import re
from datetime import UTC, datetime
from urllib.parse import urlparse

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
from dex_connectors.sdk.providerhttp import new_provider_http_client, parse_retry_after

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import LIST_DOMAINS_DEFINITION
from .models import Domain, ListDomainsInput, ListDomainsOutput


def _valid_credential(value: str) -> bool:
    return (
        isinstance(value, str)
        and 0 < len(value.encode()) <= 512
        and value.strip() == value
        and all(ord(c) > 0x20 and ord(c) != 0x7F for c in value)
    )


class Client:
    """Resolve rotated reseller credentials for each domain query."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        *,
        now: datetime | None = None,
    ) -> None:
        if (
            config is None
            or credentials is None
            or config.timeout_seconds <= 0
            or config.max_response_bytes <= 0
        ):
            raise ValueError("West configuration and credentials are required")
        parsed = urlparse(config.base_url)
        if (
            parsed.scheme not in {"https", "http"}
            or not parsed.netloc
            or parsed.path
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("West base URL must be an origin")
        self.config = config
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_http_client = http_client is None
        self.now = now

    def list_domains(self) -> "ListDomainsOperation":
        """Bind the generated listDomains Query."""
        return ListDomainsOperation(self)

    async def aclose(self) -> None:
        """Close an internally created HTTP transport."""
        if self._owns_http_client:
            await self.http_client.aclose()


class ListDomainsOperation:
    """Read one page of domains without exposing credentials to the Flow."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return LIST_DOMAINS_DEFINITION

    def _failure(self, branch: str, kind: FailureKind) -> QueryAttempt[ListDomainsOutput]:
        failure = Failure(kind, "west", "listDomains", "West domain query failed")
        if branch == "retry":
            return QueryAttempt.retry(failure)
        return QueryAttempt.branch_result(branch, ListDomainsOutput(), Receipt(), failure)

    async def invoke(self, call: Call, input: ListDomainsInput) -> QueryAttempt[ListDomainsOutput]:
        """Fetch and validate a bounded GBK encoded domain page."""
        try:
            credentials = await self.client.credentials.resolve(call)
        except (LookupError, ValueError, OSError, AttributeError):
            return self._failure("defect", FailureKind.AUTHENTICATION)
        if not _valid_credential(credentials.username) or not _valid_credential(
            credentials.api_password.reveal()
        ):
            return self._failure("defect", FailureKind.AUTHENTICATION)
        page = input.page or 1
        limit = input.limit or 20
        if not 1 <= page <= 1000000 or not 1 <= limit <= 100:
            return self._failure("defect", FailureKind.VALIDATION)
        timestamp = str(int((self.client.now or datetime.now(UTC)).timestamp() * 1000))
        token = hashlib.md5(
            (credentials.username + credentials.api_password.reveal() + timestamp).encode()
        ).hexdigest()
        params = {
            "act": "getdomains",
            "username": credentials.username,
            "time": timestamp,
            "token": token,
            "page": str(page),
            "limit": str(limit),
        }
        try:
            async with self.client.http_client.stream(
                "GET",
                self.client.config.base_url.rstrip("/") + "/api/v2/domain/",
                params=params,
                headers={"Accept": "application/json"},
                timeout=self.client.config.timeout_seconds,
                follow_redirects=False,
            ) as response:
                status = response.status_code
                if status in (408, 429) or status >= 500:
                    kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                    return QueryAttempt.retry(
                        Failure(kind, "west", "listDomains", "West.cn is temporarily unavailable"),
                        parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC)),
                    )
                body = bytearray()
                async for chunk in response.aiter_bytes():
                    if len(body) + len(chunk) > self.client.config.max_response_bytes:
                        return self._failure("invalidResponse", FailureKind.RESPONSE_TOO_LARGE)
                    body.extend(chunk)
        except httpx.HTTPError:
            return self._failure("retry", FailureKind.AVAILABILITY)
        if status != 200:
            kind = (
                FailureKind.AUTHENTICATION
                if status == 401
                else FailureKind.AUTHORIZATION
                if status == 403
                else FailureKind.PROVIDER_REJECTION
            )
            return self._failure("providerRejected", kind)
        try:
            wire = json.loads(_decode_domain_page(body), object_hook=_provider_fields)
            if not isinstance(wire, dict) or wire.get("result") is None:
                raise ValueError
            result = _integer(wire["result"])
            data = wire.get("data")
            fields = {} if data is None else data
            if not isinstance(fields, dict):
                raise ValueError
            page_number, total_pages, total = (
                _integer(fields.get(name)) for name in ("pageno", "totalpages", "total")
            )
            items = fields.get("items")
            if items is not None and not isinstance(items, list):
                raise ValueError
            domains = [_domain(item) for item in (items or [])]
            if result != 200:
                return self._failure("providerRejected", FailureKind.PROVIDER_REJECTION)
            if data is None or min(page_number, total_pages, total) < 0 or len(domains) > limit:
                raise ValueError
            for domain in domains:
                if (
                    not 0 < len(domain.name.encode()) <= 253
                    or domain.name.strip() != domain.name
                    or not 0 < len(domain.expires_at.encode()) <= 64
                ):
                    raise ValueError
        except (ValueError, UnicodeError, RecursionError):
            return self._failure("invalidResponse", FailureKind.PROTOCOL)
        return QueryAttempt.branch_result(
            "listed", ListDomainsOutput(tuple(domains), page_number, total_pages, total), Receipt(), None
        )


def _decode_domain_page(body: bytearray) -> str:
    # West’s two-byte GBK permits a single-byte euro and excludes GB18030 extension characters.
    encoded = bytearray()
    index = 0
    while index < len(body):
        lead = body[index]
        index += 1
        if lead < 128:
            encoded.append(lead)
        elif lead == 128:
            encoded.extend(b"\xa2\xe3")
        elif lead < 255 and index < len(body) and 0x40 <= body[index] < 0xFF and body[index] != 0x7F:
            trail = body[index]
            index += 1
            encoded.extend(b"\xa1\xa1" if (lead, trail) == (0xA3, 0xA0) else (lead, trail))
        else:
            encoded.append(0xFF)
    return re.sub(
        r"[\ue000-\uf8ff\ufe10-\ufe19\u9fb4-\u9fbb\u1e3f]",
        "\ufffd",
        encoded.decode("gb18030", errors="replace"),
    )


def _provider_fields(fields: dict[str, object]) -> dict[str, object]:
    return {name.lower().replace("ſ", "s"): value for name, value in fields.items()}


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("invalid provider integer")
    return value


def _domain(item: object) -> Domain:
    if item is None:
        return Domain("", "")
    if not isinstance(item, dict):
        raise ValueError("invalid domain record")
    name, expiry = item.get("domain"), item.get("expdate")
    if (name is not None and not isinstance(name, str)) or (
        expiry is not None and not isinstance(expiry, str)
    ):
        raise ValueError("invalid domain metadata")
    return Domain(name or "", expiry or "")
