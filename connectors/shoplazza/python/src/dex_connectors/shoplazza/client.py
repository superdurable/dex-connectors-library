# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Shoplazza provider Query with bounded HTTP responses."""

import json
import re
from datetime import UTC, datetime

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
from ._generated.definitions import GET_SHOP_DEFINITION
from .models import GetShopInput, GetShopOutput


class ProviderRejection(Exception):
    """Represent a definite provider refusal inside a successful HTTP exchange."""

    def __init__(self, kind: FailureKind) -> None:
        self.kind = kind


class InputDefect(Exception):
    """Represent invalid application input before any provider request."""


def _valid_secret(value: str, limit: int) -> bool:
    return (
        bool(value)
        and len(value) <= limit
        and value.strip() == value
        and all(0x20 < ord(ch) < 0x7F for ch in value)
    )


def _json_object(body: bytes) -> dict[str, object]:
    wire = json.loads(
        body.decode("utf-8", errors="replace"),
        parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
        object_pairs_hook=lambda pairs: {name.lower(): value for name, value in pairs},
    )
    if not isinstance(wire, dict):
        raise ValueError("invalid JSON object")
    return wire


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[GetShopOutput]:
    return QueryAttempt.branch_result(
        branch, GetShopOutput(), Receipt(), Failure(kind, "shoplazza", "getShop", message)
    )


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[GetShopOutput]:
    return QueryAttempt.retry(Failure(kind, "shoplazza", "getShop", message), delay)


class Client:
    """Own provider HTTP limits and resolve credentials for each attempt."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if (
            config is None
            or credentials is None
            or config.timeout_seconds < 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 0
        ):
            raise ValueError("Shoplazza configuration and credential source are required")

        domain = config.shop_domain
        if not isinstance(domain, str) or not re.fullmatch(
            r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.myshoplaza\.com", domain
        ):
            raise ValueError("invalid Shoplazza shop domain")
        self.base_url = "https://" + domain

        self.credentials = credentials
        self.max_response_bytes = config.max_response_bytes or 262_144
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds or 10)
        self._owns_client = http_client is None

    def get_shop(self) -> "GetShopOperation":
        """Bind the provider Query to this client."""
        return GetShopOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP transport only when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()


class GetShopOperation:
    """Read provider data without changing provider state."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Shoplazza client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated provider Query contract."""
        return GET_SHOP_DEFINITION

    async def invoke(self, call: Call, input: GetShopInput) -> QueryAttempt[GetShopOutput]:
        """Make one provider request and classify definite and unknown outcomes."""
        try:
            credentials = await self.client.credentials.resolve(call)
            request = self._request(credentials, input)
        except InputDefect:
            return _branch("defect", FailureKind.VALIDATION, "invalid Query input")
        except (ValueError, LookupError, OSError, AttributeError, httpx.HTTPError):
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable or invalid"
            )
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return _retry(FailureKind.AVAILABILITY, "provider request failed")
        try:
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if response.status_code == 429:
                return _retry(FailureKind.RATE_LIMIT, "provider rate limited the request", delay)
            if response.status_code == 408 or response.status_code >= 500:
                return _retry(FailureKind.AVAILABILITY, "provider is temporarily unavailable", delay)
            if response.status_code != 200:
                kind = FailureKind.PROVIDER_REJECTION
                return _branch(
                    "providerRejected", kind, "provider rejected HTTP " + str(response.status_code)
                )
            try:
                body = await read_bounded_body(response, self.client.max_response_bytes)
            except BodyTooLargeError:
                return _branch(
                    "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "provider response exceeded the limit"
                )
            except ProviderTransportError:
                return _retry(FailureKind.AVAILABILITY, "provider response was interrupted")
            try:
                output = self._parse(body)
            except ProviderRejection as rejection:
                return _branch("providerRejected", rejection.kind, "provider rejected the query")
            except (ValueError, KeyError, TypeError, UnicodeDecodeError, OverflowError):
                return _branch("invalidResponse", FailureKind.PROTOCOL, "provider returned invalid data")
            token = credentials.access_token.reveal()
            if any(token in field for field in (output.domain, output.name, output.currency)):
                return _branch(
                    "defect", FailureKind.AUTHENTICATION, "provider returned the connection credential"
                )
            return QueryAttempt.branch_result("found", output, Receipt())
        finally:
            await response.aclose()

    def _request(self, credentials: Credentials, input: GetShopInput) -> httpx.Request:
        """Build the provider request after credential and input validation."""

        token = credentials.access_token.reveal()
        if not _valid_secret(token, 2048):
            raise ValueError("invalid access token")
        return self.client.http_client.build_request(
            "GET",
            self.client.base_url + "/openapi/2027-01/shop",
            params=[("fields", field) for field in ("id", "name", "domain", "currency")],
            headers={"Accept": "application/json", "Access-Token": token},
        )

    def _parse(self, body: bytes) -> GetShopOutput:
        """Validate the provider envelope and return only declared fields."""

        envelope = _json_object(body)
        for field in ("code", "message"):
            if envelope.get(field) is not None and not isinstance(envelope[field], str):
                raise ValueError("invalid shop envelope")
        data = envelope["data"]
        if not isinstance(data, dict):
            raise ValueError("invalid shop")
        identifier, name, domain, currency = (data[field] for field in ("id", "name", "domain", "currency"))
        if (
            type(identifier) is not int
            or not 0 < identifier < (1 << 63)
            or not all(isinstance(value, str) for value in (name, domain, currency))
            or all(ch.isspace() and ch not in "\x1c\x1d\x1e\x1f" for ch in name)
            or all(ch.isspace() and ch not in "\x1c\x1d\x1e\x1f" for ch in domain)
            or len(currency.encode()) != 3
        ):
            raise ValueError("invalid shop fields")
        return GetShopOutput(identifier, name, domain, currency)
