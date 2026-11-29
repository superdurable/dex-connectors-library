# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Repeatable Harvest resource deletions."""

import json
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Generic, Protocol, TypeVar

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
    is_header_safe_credential,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)

from ._provider_json import reject_nonfinite_json_number

if TYPE_CHECKING:
    from .client import Client


class _ResourceID(Protocol):
    @property
    def id(self) -> int: ...


Input = TypeVar("Input", bound=_ResourceID)
Output = TypeVar("Output")


class HarvestDeletion(Generic[Input, Output]):
    """Delete one resource. Confirmed absence on a later attempt completes the operation."""

    def __init__(
        self,
        client: "Client",
        definition: MutationDefinition,
        collection: str,
        suffix: str,
        result: Callable[[int], Output],
    ) -> None:
        self._client = client
        self._definition = definition
        self._collection = collection
        self._suffix = suffix
        self._result = result

    def definition(self) -> MutationDefinition:
        """Return the manifest's deletion and retry contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Keep the Call ID across repeated DELETE requests."""
        return IdempotencyKey(call_id)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "harvest", self._definition.operation.operation_id, message)

    def _failed(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[Output]:
        return MutationAttempt.branch_result(branch, self._result(0), Receipt(), self._failure(kind, message))

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Validate the ID, dispatch one DELETE and classify the provider's confirmation."""
        identifier = getattr(input, "id", None)
        if type(identifier) is not int or not 0 < identifier < (1 << 63):
            return self._failed("defect", FailureKind.VALIDATION, "Harvest ID must be positive")
        try:
            key = (await self._client.credentials.resolve(call)).api_key.reveal()
        except Exception:
            return self._failed("defect", FailureKind.AUTHENTICATION, "Harvest credentials are unavailable")
        if not key or not is_header_safe_credential(key):
            return self._failed("defect", FailureKind.AUTHENTICATION, "Invalid Harvest credentials")
        try:
            request = self._client.http_client.build_request(
                "DELETE",
                f"{self._client.base_url}{self._collection}/{identifier}{self._suffix}",
                headers=self._client._account_headers(key),
            )
        except (httpx.HTTPError, ValueError):
            return self._failed("defect", FailureKind.LOCAL_DEFECT, "Invalid Harvest request")
        try:
            response, _ = await send_traced(self._client.http_client, request)
        except ProviderTransportError:
            return MutationAttempt.retry(self._failure(FailureKind.TRANSPORT, "Harvest request failed"))
        try:
            status = response.status_code
            if status in (429, 503):
                delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                return MutationAttempt.retry(
                    self._failure(
                        FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                        "Harvest deferred the deletion",
                    ),
                    delay,
                )
            if status in (200, 204):
                return MutationAttempt.branch_result("deleted", self._result(identifier), Receipt())
            if status < 400:
                return MutationAttempt.retry(
                    self._failure(FailureKind.PROTOCOL, "Unexpected Harvest deletion status")
                )
            if status in (400, 401, 403, 404, 411, 413, 414, 415, 422) and await _is_definite_refusal(
                response, self._client.max_response_bytes
            ):
                if status != 404:
                    return self._failed(
                        "providerRejected", FailureKind.PROVIDER_REJECTION, "Harvest rejected the deletion"
                    )
                if call.context is not None and call.context.attempt > 1:
                    return MutationAttempt.branch_result("deleted", self._result(identifier), Receipt())
                return self._failed("notFound", FailureKind.NOT_FOUND, "Harvest record was not found")
            return MutationAttempt.retry(
                self._failure(FailureKind.AVAILABILITY, "Harvest deletion outcome is unknown")
            )
        finally:
            await response.aclose()


async def _is_definite_refusal(response: httpx.Response, limit: int) -> bool:
    try:
        body = await read_bounded_body(response, min(limit, 65536))
        data = json.loads(body.decode("utf-8", errors="replace"), parse_constant=reject_nonfinite_json_number)
    except (BodyTooLargeError, ProviderTransportError, ValueError, RecursionError):
        return False
    if not isinstance(data, dict) or set(data) != {"error"}:
        return False
    error = data["error"]
    if isinstance(error, str):
        return any(not char.isspace() or "\x1c" <= char <= "\x1f" for char in error)
    if not isinstance(error, dict):
        return False
    fields = {key.lower(): value for key, value in error.items()}
    return (
        type(fields.get("code")) is int
        and fields["code"] == response.status_code
        and isinstance(fields.get("status"), str)
        and bool(fields["status"])
    )
