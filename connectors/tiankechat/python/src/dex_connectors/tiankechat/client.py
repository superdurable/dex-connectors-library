# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""TiankeChat knowledge catalog Query and signed HTTP transport."""

import hashlib
import hmac
import json
import math
import os
from collections.abc import Callable
from datetime import UTC, datetime
from urllib.parse import urlencode, urlsplit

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
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import LIST_KNOWLEDGE_ENTRIES_DEFINITION
from .models import KnowledgeEntry, ListKnowledgeEntriesInput, ListKnowledgeEntriesOutput


def _safe_credential(value: str) -> bool:
    return isinstance(value, str) and value != "" and all(0x21 <= ord(char) <= 0x7E for char in value)


class Client:
    """Own configuration and resolve the current app credentials per request."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        clock: Callable[[], datetime] | None = None,
        random_bytes: Callable[[int], bytes] | None = None,
    ) -> None:
        if (
            config is None
            or credentials is None
            or config.timeout_seconds < 0
            or config.max_response_bytes < 0
        ):
            raise ValueError("TiankeChat requires credentials and non-negative limits")
        defaults = Config()
        origin = validate_base_url(config.base_url or defaults.base_url)
        if urlsplit(origin).path:
            raise ValueError("TiankeChat base URL requires an origin without a path")
        self.config = Config(
            base_url=origin,
            timeout_seconds=config.timeout_seconds or defaults.timeout_seconds,
            max_response_bytes=config.max_response_bytes or defaults.max_response_bytes,
        )
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            self.config.timeout_seconds,
            address_policy="privateNetworkHTTP" if origin.startswith("http://") else "publicHTTPS",
        )
        self._owns_http_client = http_client is None
        self.clock = clock or (lambda: datetime.now(UTC))
        self.random_bytes = random_bytes or os.urandom

    def list_knowledge_entries(self) -> "ListKnowledgeEntriesOperation":
        """Bind the listKnowledgeEntries Query to this client."""
        return ListKnowledgeEntriesOperation(self)

    async def aclose(self) -> None:
        """Close only a transport owned by this client."""
        if self._owns_http_client:
            await self.http_client.aclose()


class ListKnowledgeEntriesOperation:
    """Read a page of TiankeChat knowledge metadata."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return LIST_KNOWLEDGE_ENTRIES_DEFINITION

    def _branch(self, branch: str, kind: FailureKind) -> QueryAttempt[ListKnowledgeEntriesOutput]:
        return QueryAttempt.branch_result(
            branch,
            ListKnowledgeEntriesOutput(),
            Receipt(),
            Failure(kind, "tiankechat", "listKnowledgeEntries", "TiankeChat knowledge query failed"),
        )

    def _retry(self, kind: FailureKind, delay: float = 0) -> QueryAttempt[ListKnowledgeEntriesOutput]:
        return QueryAttempt.retry(
            Failure(kind, "tiankechat", "listKnowledgeEntries", "TiankeChat request failed"), delay
        )

    async def invoke(
        self, call: Call, input: ListKnowledgeEntriesInput
    ) -> QueryAttempt[ListKnowledgeEntriesOutput]:
        """Sign and read one Go-compatible knowledge page."""
        try:
            credentials = await self.client.credentials.resolve(call)
            app_id, app_secret = credentials.app_id, credentials.app_secret.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return self._branch("defect", FailureKind.AUTHENTICATION)
        if (
            not _safe_credential(app_id)
            or not app_id.startswith(("ap_", "sb_"))
            or len(app_id) > 128
            or not _safe_credential(app_secret)
            or not app_secret.startswith("tks_")
            or len(app_secret) > 512
        ):
            return self._branch("defect", FailureKind.AUTHENTICATION)
        if not isinstance(input, ListKnowledgeEntriesInput):
            return self._branch("defect", FailureKind.VALIDATION)
        page, limit = input.page or 1, input.limit or 20
        if (
            not isinstance(page, int)
            or not isinstance(limit, int)
            or page < 1
            or page > 1_000_000
            or limit < 1
            or limit > 100
        ):
            return self._branch("defect", FailureKind.VALIDATION)
        try:
            nonce_bytes = self.client.random_bytes(16)
            if len(nonce_bytes) != 16:
                return self._retry(FailureKind.AVAILABILITY)
            nonce = nonce_bytes.hex()
        except (ValueError, OSError):
            return self._retry(FailureKind.AVAILABILITY)
        timestamp = str(math.floor(self.client.clock().timestamp()))
        path = "/api/openapi/knowledge?" + urlencode({"limit": limit, "page": page})
        sign_text = "\n".join((timestamp, nonce, "GET", path, ""))
        signature = hmac.new(app_secret.encode(), sign_text.encode(), hashlib.sha256).hexdigest()
        request = self.client.http_client.build_request(
            "GET",
            self.client.config.base_url.rstrip("/") + path,
            headers={
                "Accept": "application/json",
                "X-App-Id": app_id,
                "X-Timestamp": timestamp,
                "X-Nonce": nonce,
                "X-Signature": signature,
            },
        )
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return self._retry(FailureKind.AVAILABILITY)
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return self._retry(FailureKind.RATE_LIMIT, delay)
            if status == 408 or status >= 500:
                return self._retry(FailureKind.AVAILABILITY, delay)
            try:
                body = await read_bounded_body(response, self.client.config.max_response_bytes)
            except BodyTooLargeError:
                return self._branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE)
            except ProviderTransportError:
                return self._retry(FailureKind.AVAILABILITY)
            if status != 200:
                kind = (
                    FailureKind.AUTHENTICATION
                    if status == 401
                    else FailureKind.AUTHORIZATION
                    if status == 403
                    else FailureKind.PROVIDER_REJECTION
                )
                return self._branch("providerRejected", kind)
        finally:
            await response.aclose()
        try:
            wire = json.loads(
                body.decode("utf-8", errors="replace"),
                object_pairs_hook=_provider_fields,
                parse_constant=_invalid_number,
            )
            if not isinstance(wire, dict) or type(wire.get("ok")) is not bool:
                raise ValueError("invalid knowledge envelope")
            total, response_page, response_limit = (
                _signed_integer(wire.get(key)) for key in ("total", "page", "limit")
            )
            items = wire.get("items")
            if items is not None and not isinstance(items, list):
                raise ValueError("invalid knowledge entries")
            entries: list[KnowledgeEntry] = []
            valid_entries = True
            for item in items or []:
                if item is None:
                    item = {}
                if not isinstance(item, dict):
                    raise ValueError("invalid knowledge entry")
                identifier = _signed_integer(item.get("id"))
                hits = _signed_integer(item.get("hit_count"))
                active = item.get("active")
                category = item.get("category")
                if category is None:
                    category = ""
                if not isinstance(category, str) or active is not None and type(active) is not bool:
                    raise ValueError("invalid knowledge entry fields")
                if (
                    identifier is None
                    or identifier <= 0
                    or hits is None
                    or hits < 0
                    or active is None
                    or len(category.encode()) > 256
                ):
                    valid_entries = False
                else:
                    entries.append(KnowledgeEntry(identifier, category, active, hits))
            if not wire["ok"]:
                return self._branch("providerRejected", FailureKind.PROVIDER_REJECTION)
            if (
                total is None
                or total < 0
                or response_page is None
                or response_page < 1
                or response_limit is None
                or response_limit < 1
                or items is None
                or len(items) > limit
                or not valid_entries
            ):
                raise ValueError("invalid knowledge pagination or entry metadata")
        except (ValueError, RecursionError):
            return self._branch("invalidResponse", FailureKind.PROTOCOL)
        return QueryAttempt.branch_result(
            "listed",
            ListKnowledgeEntriesOutput(tuple(entries), total, response_page, response_limit),
            Receipt(),
        )


def _provider_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    return {name.lower(): value for name, value in pairs}


def _signed_integer(value: object) -> int | None:
    if value is None:
        return None
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("invalid signed integer")
    return value


def _invalid_number(text: str) -> None:
    raise ValueError("invalid JSON number")
