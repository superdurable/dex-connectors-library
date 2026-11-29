# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Heap user-property updates with Go-compatible outcomes."""

from __future__ import annotations

import calendar
import hashlib
import json
import re
from datetime import UTC, datetime
from typing import Any, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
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
from ._generated.definitions import (
    SET_ACCOUNT_PROPERTIES_DEFINITION,
    SET_USER_PROPERTIES_DEFINITION,
    TRACK_EVENT_DEFINITION,
)
from .models import (
    AccountPropertiesResult,
    EventTracked,
    SetAccountPropertiesInput,
    SetUserPropertiesInput,
    TrackEventInput,
    UserPropertiesResult,
)

_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


Acceptance = TypeVar("Acceptance", UserPropertiesResult, AccountPropertiesResult, EventTracked)


def _invalid(operation: str, result: Acceptance, message: str) -> MutationAttempt[Acceptance]:
    return MutationAttempt.branch_result(
        "defect", result, Receipt(), Failure(FailureKind.VALIDATION, "heap", operation, message)
    )


def _valid_app_id(app_id: str) -> bool:
    return isinstance(app_id, str) and 0 < len(app_id) <= 32 and all("0" <= digit <= "9" for digit in app_id)


def _utf8_length(value: object) -> int | None:
    if not isinstance(value, str):
        return None
    try:
        return len(value.encode("utf-8"))
    except UnicodeEncodeError:
        return None


def _has_text(value: str) -> bool:
    return any(not ch.isspace() or ch in "\x1c\x1d\x1e\x1f" for ch in value)


def _valid_name(value: str, limit: int) -> bool:
    size = _utf8_length(value)
    return size is not None and size <= limit and _has_text(value)


def _valid_properties(properties: dict[str, str] | None, operation: str) -> bool:
    if properties is None:
        return operation == "trackEvent"
    if (
        not isinstance(properties, dict)
        or len(properties) > 50
        or not properties
        and operation != "trackEvent"
    ):
        return False
    for key, value in properties.items():
        size = _utf8_length(value)
        if not _valid_name(key, 1023) or size is None or size >= 1024:
            return False
        if operation == "setUserProperties" and key.lower() == "id":
            return False
        if operation == "trackEvent" and key in {"user_id", "session_id", "screen_name"}:
            return False
    return True


_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))"
)


def _valid_timestamp(value: str) -> bool:
    if value == "":
        return True
    match = _TIMESTAMP.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        return False
    year, month, day, hour, minute, second, offset_hour, offset_minute = (
        int(part or "0") for part in match.groups()
    )
    return (
        1 <= month <= 12
        and 1 <= day <= calendar.monthrange(year, month)[1]
        and hour < 24
        and minute < 60
        and second < 60
        and offset_hour <= 24
        and offset_minute <= 60
    )


def _definite_refusal(body: bytes) -> bool:
    try:
        error = json.loads(body.decode("utf-8", errors="replace"))
    except (ValueError, RecursionError):
        return False
    if not isinstance(error, dict) or len(error) != 1:
        return False
    key, value = next(iter(error.items()))
    return key.lower() == "error" and isinstance(value, str) and bool(value)


class Client:
    """Send Heap requests without credentials; app ID selects the environment."""

    def __init__(self, config: Config, http_client: httpx.AsyncClient | None = None) -> None:
        if config is None or not _valid_app_id(config.app_id):
            raise ValueError("Heap appId must contain decimal digits")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Heap request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.app_id = config.app_id
        self.max_response_bytes = config.max_response_bytes
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def set_user_properties(self) -> SetUserPropertiesOperation:
        """Bind the Heap property update Mutation to this client."""
        return SetUserPropertiesOperation(self)

    def track_event(self) -> TrackEventOperation:
        """Bind server-side event tracking to this Heap environment."""
        return TrackEventOperation(self)

    def set_account_properties(self) -> SetAccountPropertiesOperation:
        """Bind absolute account-property updates to this Heap environment."""
        return SetAccountPropertiesOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client only when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _send(
        self, operation: str, path: str, document: dict[str, Any], success: str, result: type[Acceptance]
    ) -> MutationAttempt[Acceptance]:
        def failure(kind: FailureKind, message: str) -> Failure:
            return Failure(kind, "heap", operation, message)

        serialized = json.dumps(document, ensure_ascii=False, separators=(",", ":"))
        # Go's JSON encoder escapes these characters before applying the payload limit.
        for character in ("&", "<", ">", "\u2028", "\u2029"):
            serialized = serialized.replace(character, f"\\u{ord(character):04x}")
        body = serialized.encode()
        if len(body) > 65536:
            return _invalid(operation, result(), "Heap payload exceeds the limit")
        try:
            request = self.http_client.build_request(
                "POST",
                self.base_url + path,
                content=body,
                headers={"Content-Type": "application/json", "Accept": "application/json"},
            )
        except (httpx.HTTPError, ValueError):
            return MutationAttempt.branch_result(
                "defect",
                result(),
                Receipt(),
                failure(FailureKind.LOCAL_DEFECT, "Heap request could not be built"),
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return MutationAttempt.retry(failure(FailureKind.TRANSPORT, "Heap response is unavailable"))
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return MutationAttempt.retry(
                    failure(FailureKind.RATE_LIMIT, "Heap rate limited the request"), delay
                )
            if status == 408 or status >= 500:
                return MutationAttempt.retry(
                    failure(FailureKind.AVAILABILITY, "Heap is temporarily unavailable"), delay
                )
            if status != 200:
                refused = status in _DEFINITE_REFUSAL_STATUSES
                if refused and operation != "setUserProperties":
                    try:
                        refused = _definite_refusal(
                            await read_bounded_body(response, self.max_response_bytes)
                        )
                    except (BodyTooLargeError, ProviderTransportError):
                        refused = False
                if refused:
                    return MutationAttempt.branch_result(
                        "providerRejected",
                        result(),
                        Receipt(),
                        failure(FailureKind.PROVIDER_REJECTION, f"Heap rejected HTTP {status}"),
                    )
                return MutationAttempt.retry(
                    failure(FailureKind.AVAILABILITY, "Heap write outcome is unknown"), delay
                )
            try:
                await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return MutationAttempt.retry(
                    failure(FailureKind.RESPONSE_TOO_LARGE, "Heap confirmation exceeded the limit")
                )
            except ProviderTransportError:
                return MutationAttempt.retry(
                    failure(FailureKind.TRANSPORT, "Heap confirmation was interrupted")
                )
            return MutationAttempt.branch_result(success, result(True), Receipt())
        finally:
            await response.aclose()


class SetUserPropertiesOperation:
    """Overwrite selected string properties for a stable Heap identity."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Heap client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return SET_USER_PROPERTIES_DEFINITION

    def idempotency_key(self, call_id: CallID, _input: SetUserPropertiesInput) -> IdempotencyKey:
        """Derive the stable SHA-256 key for this Dex call."""
        return IdempotencyKey(hashlib.sha256(str(call_id).encode()).hexdigest())

    async def invoke(
        self, call: Call, input: SetUserPropertiesInput
    ) -> MutationAttempt[UserPropertiesResult]:
        """Overwrite selected string properties for a stable Heap identity."""
        if (
            not isinstance(input, SetUserPropertiesInput)
            or not _valid_name(input.identity, 255)
            or not _valid_properties(input.properties, "setUserProperties")
        ):
            return _invalid("setUserProperties", UserPropertiesResult(), "Invalid Heap input")
        document: dict[str, Any] = {"app_id": self.client.app_id, "identity": input.identity}
        document["properties"] = dict(sorted((input.properties or {}).items()))
        return await self.client._send(
            "setUserProperties", "/api/add_user_properties", document, "accepted", UserPropertiesResult
        )


class SetAccountPropertiesOperation:
    """Overwrite selected string properties for a stable Heap account."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Heap client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return SET_ACCOUNT_PROPERTIES_DEFINITION

    def idempotency_key(self, call_id: CallID, _input: SetAccountPropertiesInput) -> IdempotencyKey:
        """Derive the stable SHA-256 key for this Dex call."""
        return IdempotencyKey(hashlib.sha256(str(call_id).encode()).hexdigest())

    async def invoke(
        self, call: Call, input: SetAccountPropertiesInput
    ) -> MutationAttempt[AccountPropertiesResult]:
        """Overwrite selected string properties for a stable Heap account."""
        if (
            not isinstance(input, SetAccountPropertiesInput)
            or not _valid_name(input.account_id, 255)
            or not _valid_properties(input.properties, "setAccountProperties")
        ):
            return _invalid("setAccountProperties", AccountPropertiesResult(), "Invalid Heap input")
        document: dict[str, Any] = {"app_id": self.client.app_id, "account_id": input.account_id}
        document["properties"] = dict(sorted((input.properties or {}).items()))
        return await self.client._send(
            "setAccountProperties",
            "/api/add_account_properties",
            document,
            "accepted",
            AccountPropertiesResult,
        )


class TrackEventOperation:
    """Record one server-side event with a stable provider deduplication key."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Heap client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return TRACK_EVENT_DEFINITION

    def idempotency_key(self, call_id: CallID, _input: TrackEventInput) -> IdempotencyKey:
        """Derive the stable SHA-256 key for this Dex call."""
        return IdempotencyKey(hashlib.sha256(str(call_id).encode()).hexdigest())

    async def invoke(self, call: Call, input: TrackEventInput) -> MutationAttempt[EventTracked]:
        """Record one server-side event with a stable provider deduplication key."""
        if (
            not isinstance(input, TrackEventInput)
            or not _valid_name(input.identity, 255)
            or not _valid_properties(input.properties, "trackEvent")
            or not _valid_name(input.event, 1024)
            or not _valid_timestamp(input.timestamp)
        ):
            return _invalid("trackEvent", EventTracked(), "Invalid Heap input")
        document: dict[str, Any] = {"app_id": self.client.app_id, "identity": input.identity}
        document["event"] = input.event
        if input.timestamp:
            document["timestamp"] = input.timestamp
        if input.properties:
            document["properties"] = dict(sorted(input.properties.items()))
        document["idempotency_key"] = str(call.idempotency_key)
        return await self.client._send("trackEvent", "/api/track", document, "tracked", EventTracked)
