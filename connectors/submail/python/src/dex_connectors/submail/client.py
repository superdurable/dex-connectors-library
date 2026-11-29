# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Submail provider Query with bounded HTTP responses."""

import json
from datetime import UTC, datetime
from urllib.parse import urlsplit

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
from ._generated.definitions import GET_SMS_BALANCE_DEFINITION
from .models import GetSMSBalanceInput, SMSBalance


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


def _valid_base_url(value: str) -> str:
    root = validate_base_url(value)
    if urlsplit(root).path:
        raise ValueError("SUBMAIL API URL must be a host root")
    return root


def _json_object(body: bytes) -> dict[str, object]:
    wire = json.loads(body.decode("utf-8"), parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    if not isinstance(wire, dict):
        raise ValueError("invalid JSON object")
    fields: dict[str, object] = {}
    for key, value in wire.items():
        name = key.lower()
        if name in ("status", "balance", "transactional_balance", "code") and value is not None:
            if not isinstance(value, str):
                raise ValueError("invalid balance field")
            fields[name] = value
    return fields


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[SMSBalance]:
    return QueryAttempt.branch_result(
        branch, SMSBalance(), Receipt(), Failure(kind, "submail", "getSMSBalance", message)
    )


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[SMSBalance]:
    return QueryAttempt.retry(Failure(kind, "submail", "getSMSBalance", message), delay)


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
            or config.max_response_bytes < 0
        ):
            raise ValueError("Submail configuration and credential source are required")

        defaults = Config()
        self.base_url = _valid_base_url(config.base_url or defaults.base_url)

        self.credentials = credentials
        self.max_response_bytes = config.max_response_bytes or defaults.max_response_bytes
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or defaults.timeout_seconds
        )
        self._owns_client = http_client is None

    def get_sms_balance(self) -> "GetSMSBalanceOperation":
        """Bind the provider Query to this client."""
        return GetSMSBalanceOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP transport only when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()


class GetSMSBalanceOperation:
    """Read provider data without changing provider state."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Submail client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated provider Query contract."""
        return GET_SMS_BALANCE_DEFINITION

    async def invoke(self, call: Call, input: GetSMSBalanceInput) -> QueryAttempt[SMSBalance]:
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
            return _retry(FailureKind.TRANSPORT, "provider request failed")
        try:
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if response.status_code == 429:
                return _retry(FailureKind.RATE_LIMIT, "provider rate limited the request", delay)
            if response.status_code == 408 or response.status_code >= 500:
                return _retry(FailureKind.AVAILABILITY, "provider is temporarily unavailable", delay)
            try:
                body = await read_bounded_body(response, self.client.max_response_bytes)
            except BodyTooLargeError:
                return _branch(
                    "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "provider response exceeded the limit"
                )
            except ProviderTransportError:
                return _retry(FailureKind.TRANSPORT, "provider response was interrupted")
            if response.status_code != 200:
                kind = FailureKind.PROVIDER_REJECTION
                return _branch(
                    "providerRejected", kind, "provider rejected HTTP " + str(response.status_code)
                )
            try:
                output = self._parse(body)
            except ProviderRejection as rejection:
                return _branch("providerRejected", rejection.kind, "provider rejected the query")
            except (ValueError, KeyError, TypeError, UnicodeDecodeError, OverflowError):
                return _branch("invalidResponse", FailureKind.PROTOCOL, "provider returned invalid data")
            return QueryAttempt.branch_result("found", output, Receipt())
        finally:
            await response.aclose()

    def _request(self, credentials: Credentials, input: GetSMSBalanceInput) -> httpx.Request:
        """Build the provider request after credential and input validation."""

        app_id, app_key = credentials.app_id, credentials.app_key.reveal()
        if not _valid_secret(app_id, 128) or not app_key or any(ch in app_key for ch in "\r\n"):
            raise ValueError("invalid SUBMAIL credentials")
        return self.client.http_client.build_request(
            "POST",
            self.client.base_url + "/balance/sms.json",
            data={"appid": app_id, "signature": app_key},
            headers={"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"},
        )

    def _parse(self, body: bytes) -> SMSBalance:
        """Validate the provider envelope and return only declared fields."""

        envelope = _json_object(body)
        if envelope.get("status") == "error":
            raise ProviderRejection(FailureKind.PROVIDER_REJECTION)
        if envelope.get("status") != "success":
            raise ValueError("invalid status")
        general, transactional = envelope.get("balance"), envelope.get("transactional_balance")
        if not isinstance(general, str) or not isinstance(transactional, str):
            raise ValueError("invalid credit balance")
        if any(
            not value or len(value) > 30 or not value.isascii() or not value.isdigit()
            for value in (general, transactional)
        ):
            raise ValueError("invalid credit balance")
        return SMSBalance(general, transactional)
