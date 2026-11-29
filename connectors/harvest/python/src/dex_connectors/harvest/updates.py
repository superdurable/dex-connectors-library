# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Absolute updates to Harvest records."""

import calendar
import ipaddress
import json
import re
import sys
from collections.abc import Callable
from dataclasses import fields
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Generic, TypeVar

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

from . import models
from ._provider_json import is_definite_refusal, provider_fields, reject_nonfinite_json_number

if TYPE_CHECKING:
    from .client import Client

Input = TypeVar("Input")
Output = TypeVar("Output")


class HarvestUpdate(Generic[Input, Output]):
    """Set absolute field values and retry until Harvest confirms a complete record."""

    def __init__(
        self,
        client: "Client",
        definition: MutationDefinition,
        collection: str,
        input_type: type[Input],
        result: type[Output],
        decode: Callable[[Any], Output],
    ) -> None:
        self._client = client
        self._definition = definition
        self._collection = collection
        self._input_type = input_type
        self._result = result
        self._decode = decode

    def definition(self) -> MutationDefinition:
        """Return the operation identity and retry contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Keep the same Call ID across PATCH attempts."""
        return IdempotencyKey(call_id)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "harvest", self._definition.operation.operation_id, message)

    def _failed(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[Output]:
        return MutationAttempt.branch_result(branch, self._result(), Receipt(), self._failure(kind, message))

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Patch only supplied fields. Preserve explicit zero, false and empty values."""
        path = self._collection
        if not isinstance(input, self._input_type):
            return self._failed("defect", FailureKind.VALIDATION, "Unexpected Harvest input")
        if path != "/company":
            identifier = getattr(input, "id", None)
            if not _positive_id(identifier):
                return self._failed("defect", FailureKind.VALIDATION, "Invalid Harvest record ID")
            path += f"/{identifier}"
        payload = _patch_fields(input)
        if (
            not payload
            or not all(_valid_value(key, value) for key, value in payload.items())
            or (payload.get("due_date") and payload.get("payment_term") not in (None, "", "custom"))
        ):
            return self._failed("defect", FailureKind.VALIDATION, "Invalid Harvest update fields")
        return await self._send_patch(call, path, payload, "updated")

    async def _send_patch(
        self, call: Call, path: str, payload: dict[str, Any] | None, success: str
    ) -> MutationAttempt[Output]:
        try:
            key = (await self._client.credentials.resolve(call)).api_key.reveal()
        except Exception:
            return self._failed("defect", FailureKind.AUTHENTICATION, "Harvest credentials are unavailable")
        if not key or not is_header_safe_credential(key):
            return self._failed("defect", FailureKind.AUTHENTICATION, "Invalid Harvest credentials")
        try:
            request = self._client.http_client.build_request(
                "PATCH",
                self._client.base_url + path,
                headers=self._client._account_headers(key),
                json=payload,
            )
        except (ValueError, httpx.HTTPError):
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
                        "Harvest deferred the update",
                    ),
                    delay,
                )
            if status in (200, 204):
                try:
                    body = await read_bounded_body(response, self._client.max_response_bytes)
                except (BodyTooLargeError, ProviderTransportError):
                    return MutationAttempt.retry(
                        self._failure(FailureKind.TRANSPORT, "Harvest update response was interrupted")
                    )
                try:
                    record = self._decode(
                        json.loads(
                            body.decode("utf-8", errors="replace"),
                            object_hook=provider_fields,
                            parse_constant=reject_nonfinite_json_number,
                        )
                    )
                except (ValueError, TypeError, RecursionError, OverflowError):
                    return MutationAttempt.retry(
                        self._failure(FailureKind.PROTOCOL, "Invalid Harvest update confirmation")
                    )
                return MutationAttempt.branch_result(success, record, Receipt())
            if status < 400:
                return MutationAttempt.retry(
                    self._failure(FailureKind.PROTOCOL, "Unexpected Harvest update status")
                )
            if status in (400, 401, 403, 404, 411, 413, 414, 415, 422) and await is_definite_refusal(
                response, self._client.max_response_bytes
            ):
                if status == 404:
                    branch = "providerRejected" if self._collection == "/company" else "notFound"
                    return self._failed(branch, FailureKind.NOT_FOUND, "Harvest record was not found")
                return self._failed(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "Harvest rejected the update"
                )
            return MutationAttempt.retry(
                self._failure(FailureKind.AVAILABILITY, "Harvest update outcome is unknown")
            )
        finally:
            await response.aclose()


class HarvestTimerStop(HarvestUpdate[models.TimeEntryActionInput, models.TimeEntry]):
    """Stop a timer, reading its running state before repeating a previous attempt."""

    async def invoke(
        self, call: Call, input: models.TimeEntryActionInput
    ) -> MutationAttempt[models.TimeEntry]:
        """Send one stop request when the timer still needs confirmation."""
        if not isinstance(input, models.TimeEntryActionInput) or not _positive_id(input.id):
            return self._failed("defect", FailureKind.VALIDATION, "Invalid Harvest time entry ID")
        path = f"/time_entries/{input.id}"
        if call.context is not None and call.context.attempt > 1:
            confirmation = await self._read_timer(call, path)
            if confirmation is not None:
                return confirmation
        return await self._send_patch(call, path + "/stop", None, "stopped")

    async def _read_timer(self, call: Call, path: str) -> MutationAttempt[models.TimeEntry] | None:
        try:
            key = (await self._client.credentials.resolve(call)).api_key.reveal()
            if not key or not is_header_safe_credential(key):
                raise ValueError("Invalid Harvest token")
        except Exception:
            return MutationAttempt.retry(
                self._failure(FailureKind.AUTHENTICATION, "Cannot confirm the earlier stop")
            )
        try:
            request = self._client.http_client.build_request(
                "GET", self._client.base_url + path, headers=self._client._account_headers(key)
            )
        except (httpx.HTTPError, ValueError):
            return self._failed("defect", FailureKind.LOCAL_DEFECT, "Cannot build the timer read-back")
        try:
            response, _ = await send_traced(self._client.http_client, request)
        except ProviderTransportError:
            return MutationAttempt.retry(self._failure(FailureKind.TRANSPORT, "Cannot read the timer state"))
        try:
            if response.status_code == 404:
                return self._failed("notFound", FailureKind.NOT_FOUND, "Harvest time entry was not found")
            if response.status_code != 200:
                return MutationAttempt.retry(
                    self._failure(FailureKind.AVAILABILITY, "Timer read-back is unavailable")
                )
            try:
                body = await read_bounded_body(response, self._client.max_response_bytes)
            except (BodyTooLargeError, ProviderTransportError):
                return MutationAttempt.retry(
                    self._failure(FailureKind.TRANSPORT, "Timer read-back was interrupted")
                )
            try:
                document = json.loads(
                    body.decode("utf-8", errors="replace"),
                    object_hook=provider_fields,
                    parse_constant=reject_nonfinite_json_number,
                )
                if not isinstance(document, dict) or type(document.get("is_running")) is not bool:
                    raise ValueError("Missing Harvest timer state")
                if document["is_running"]:
                    return None
                record = self._decode(document)
            except (ValueError, TypeError, OverflowError, RecursionError):
                return MutationAttempt.retry(
                    self._failure(FailureKind.PROTOCOL, "Invalid Harvest timer state")
                )
            return MutationAttempt.branch_result("stopped", record, Receipt())
        finally:
            await response.aclose()


def _patch_fields(input: Any) -> dict[str, Any]:
    return {
        ("weekly_capacity" if field.name == "weekly_capacity_seconds" else field.name): value
        for field in fields(input)
        if field.name != "id" and (value := getattr(input, field.name)) is not None
    }


def _positive_id(value: Any) -> bool:
    return type(value) is int and 0 < value < 1 << 63


def _valid_value(key: str, value: Any) -> bool:
    if key in (
        "is_active",
        "is_default",
        "billable_by_default",
        "is_contractor",
        "wants_timestamp_timers",
        "billable",
    ):
        return isinstance(value, bool)
    if key in ("project_id", "task_id"):
        return _positive_id(value)
    if key == "weekly_capacity":
        return type(value) is int and 1 <= value <= 604800
    if key in ("hours", "default_hourly_rate", "total_cost"):
        return (
            type(value) in (float, int)
            and 0 <= value <= sys.float_info.max
            and (key != "total_cost" or value > 0)
        )
    if not isinstance(value, str):
        return False
    if key in ("name", "first_name", "last_name"):
        return (
            any(not char.isspace() or "\x1c" <= char <= "\x1f" for char in value)
            and len(value.encode()) <= 255
        )
    if key == "currency":
        return value == "" or re.fullmatch("[A-Z]{3}", value) is not None
    if key == "email":
        return _valid_email(value)
    if key in ("due_date", "spent_date"):
        return (key == "due_date" and value == "") or is_harvest_date(value)
    if key == "payment_term":
        return value in ("", "custom", "upon receipt", "net 15", "net 30", "net 45", "net 60")
    limits = {"code": 255, "address": 10000, "notes": 10000, "number": 100, "subject": 500}
    return key in limits and len(value.encode()) <= limits[key]


def _valid_email(value: str) -> bool:
    if not value:
        return True
    local, separator, domain = value.partition("@")
    if not separator or len(value.encode()) > 320:
        return False

    def dot_atom(text: str) -> bool:
        return all(
            part
            and all(ord(char) >= 128 or ("!" <= char <= "~" and char not in '()<>[]:;@\\,"') for char in part)
            for part in text.split(".")
        )

    if not dot_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        try:
            return "%" not in domain and bool(ipaddress.ip_address(domain[1:-1]))
        except ValueError:
            return False
    return dot_atom(domain)


def is_harvest_date(text: str) -> bool:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        return False
    year, month, day = map(int, text.split("-"))
    return 1 <= month <= 12 and 1 <= day <= calendar.monthrange(year, month)[1]
