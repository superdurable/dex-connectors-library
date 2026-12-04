# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Zhihu API quota Query with Go-compatible outcomes."""

import json
import math
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, cast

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
from ._generated.definitions import LIST_QUOTAS_DEFINITION
from .models import ListQuotasInput, Quota, QuotaPage


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[QuotaPage]:
    return QueryAttempt.branch_result(
        branch, QuotaPage(), Receipt(), Failure(kind, "zhihu", "listQuotas", message)
    )


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[QuotaPage]:
    return QueryAttempt.retry(Failure(kind, "zhihu", "listQuotas", message), delay)


class Client:
    """Own Zhihu settings and resolve the Access Secret for each Query."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("configuration and credentials are required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Zhihu timeout and response limit must be positive")
        self.base_url = validate_base_url(config.base_url or Config().base_url)
        self.credentials = credentials
        self.max_response_bytes = config.max_response_bytes or Config().max_response_bytes
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or Config().timeout_seconds
        )
        self._owns_client = http_client is None
        self.clock = clock or (lambda: datetime.now(UTC))

    def list_quotas(self) -> "ListQuotasOperation":
        """Bind the listQuotas Query."""
        return ListQuotasOperation(self)

    async def aclose(self) -> None:
        """Close only an HTTP client this instance created."""
        if self._owns_client:
            await self.http_client.aclose()


class ListQuotasOperation:
    """Read the account's enabled API quota page."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("provider client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query identity and retry policy."""
        return LIST_QUOTAS_DEFINITION

    async def invoke(self, call: Call, input: ListQuotasInput) -> QueryAttempt[QuotaPage]:
        """Make one read-only provider request."""
        try:
            credentials = await self.client.credentials.resolve(call)
            secret = credentials.access_secret.reveal()
            if (
                not secret
                or len(secret) > 2048
                or secret.strip() != secret
                or secret.lower().startswith("bearer ")
                or any(ord(character) <= 0x20 or ord(character) >= 0x7F for character in secret)
            ):
                raise ValueError("invalid secret")
        except (ValueError, LookupError, OSError, AttributeError):
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Zhihu connection secret is unavailable or invalid"
            )
        try:
            request = self.client.http_client.build_request(
                "GET",
                self.client.base_url + "/api/v1/quota",
                headers={
                    "Accept": "application/json",
                    "Authorization": f"Bearer {secret}",
                    "X-Request-Timestamp": str(math.floor(self.client.clock().timestamp())),
                },
            )
        except (httpx.HTTPError, ValueError):
            return _branch("defect", FailureKind.VALIDATION, "quota request is invalid")
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return _retry(FailureKind.AVAILABILITY, "Zhihu request failed")
        try:
            delay = parse_retry_after(response.headers.get("Retry-After", ""), self.client.clock())
            status = response.status_code
            if status == 429:
                return _retry(FailureKind.RATE_LIMIT, "Zhihu rate limited the request", delay)
            if status == 408 or status >= 500:
                return _retry(FailureKind.AVAILABILITY, "Zhihu is temporarily unavailable", delay)
            try:
                body = await read_bounded_body(response, self.client.max_response_bytes)
            except BodyTooLargeError:
                return _branch(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Zhihu response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _retry(FailureKind.AVAILABILITY, "Zhihu response was interrupted")
        finally:
            await response.aclose()
        if status != 200:
            kind = (
                FailureKind.AUTHENTICATION
                if status == 401
                else FailureKind.AUTHORIZATION
                if status == 403
                else FailureKind.VALIDATION
                if status in (400, 404)
                else FailureKind.PROVIDER_REJECTION
            )
            return _branch("providerRejected", kind, f"Zhihu rejected the query with HTTP {status}")
        return _decode_quotas(body, delay)


def _decode_quotas(body: bytes, delay: float) -> QueryAttempt[QuotaPage]:
    try:
        document: Any = json.loads(
            body.decode("utf-8", errors="replace"),
            object_pairs_hook=_provider_fields,
            parse_constant=_reject_nonfinite,
        )
    except (ValueError, UnicodeDecodeError):
        return _branch("invalidResponse", FailureKind.PROTOCOL, "Zhihu returned an invalid quota response")
    if not isinstance(document, dict) or not _is_int64(document.get("code")):
        return _branch("invalidResponse", FailureKind.PROTOCOL, "Zhihu returned an invalid quota response")
    code = document["code"]
    entries = document.get("data")
    if entries is not None and (
        not isinstance(entries, list) or any(not _has_quota_field_types(entry) for entry in entries)
    ):
        return _branch("invalidResponse", FailureKind.PROTOCOL, "Zhihu returned invalid quota fields")
    if code == 30001:
        return _retry(FailureKind.RATE_LIMIT, "Zhihu rate limited the request", delay)
    if code == 90001:
        return _retry(FailureKind.AVAILABILITY, "Zhihu quota data is temporarily unavailable", delay)
    if code == 20001:
        return _branch("providerRejected", FailureKind.AUTHENTICATION, "Zhihu rejected the Access Secret")
    if code == 10001:
        return _branch("providerRejected", FailureKind.VALIDATION, "Zhihu rejected the quota request")
    if code != 0:
        return _branch(
            "providerRejected", FailureKind.PROVIDER_REJECTION, f"Zhihu rejected the query with code {code}"
        )
    if not isinstance(entries, list) or len(entries) > 100:
        return _branch("invalidResponse", FailureKind.PROTOCOL, "Zhihu returned an invalid quota response")
    quotas = []
    for entry in entries:
        if not isinstance(entry, dict):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Zhihu returned an invalid quota response"
            )
        api_id, api_name = entry.get("apiid"), entry.get("apiname")
        total_quota = entry.get("totalquota")
        total_used = entry.get("totalused")
        remaining_quota = entry.get("remainingquota")
        if (
            not isinstance(api_id, str)
            or not api_id
            or not isinstance(api_name, str)
            or not api_name
            or any(
                type(value) is not int or value < 0 for value in (total_quota, total_used, remaining_quota)
            )
        ):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Zhihu returned an invalid quota response"
            )
        quotas.append(
            Quota(api_id, api_name, cast(int, total_quota), cast(int, total_used), cast(int, remaining_quota))
        )
    return QueryAttempt.branch_result("listed", QuotaPage(tuple(quotas)), Receipt())


def _provider_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    return {key.lower(): value for key, value in pairs}


def _reject_nonfinite(token: str) -> None:
    raise ValueError("invalid JSON number")


def _is_int64(value: object) -> bool:
    return type(value) is int and -(1 << 63) <= value < (1 << 63)


def _has_quota_field_types(entry: object) -> bool:
    if entry is None:
        return True
    return (
        isinstance(entry, dict)
        and all(entry.get(key) is None or isinstance(entry[key], str) for key in ("apiid", "apiname"))
        and all(
            entry.get(key) is None or _is_int64(entry[key])
            for key in ("totalquota", "totalused", "remainingquota")
        )
    )
