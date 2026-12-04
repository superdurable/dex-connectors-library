# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Harvest record creation with durable dispatch and ID-based recovery."""

import json
import re
from collections.abc import Callable
from dataclasses import fields
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Generic, Protocol, TypeVar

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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import models
from ._provider_json import is_definite_refusal, provider_fields, reject_nonfinite_json_number
from .updates import _positive_id, _valid_value

if TYPE_CHECKING:
    from .client import Client


class _CreatedRecord(Protocol):
    @property
    def id(self) -> int: ...


Input = TypeVar("Input")
Output = TypeVar("Output", bound=_CreatedRecord)


class HarvestCreation(Generic[Input, Output]):
    """Create a record with a stable Call ID, a bounded send count and recovery by provider ID."""

    def __init__(
        self,
        client: "Client",
        definition: MutationDefinition,
        path: str,
        input_type: type[Input],
        output_type: type[Output],
        decode: Callable[[Any], Output],
    ) -> None:
        self._client = client
        self._definition = definition
        self._path = path
        self._input_type = input_type
        self._output_type = output_type
        self._decode = decode

    def definition(self) -> MutationDefinition:
        """Return the connector's creation contract and default send budget."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Use the Dex Call ID to identify all attempts at the same creation."""
        return IdempotencyKey(call_id)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "harvest", self._definition.operation.operation_id, message)

    async def _credential(self, call: Call) -> str:
        key = (await self._client.credentials.resolve(call)).api_key.reveal()
        if not key or not is_header_safe_credential(key):
            raise ValueError("Invalid Harvest credentials")
        return key

    async def _read_record(self, response: httpx.Response) -> Output:
        body = await read_bounded_body(response, self._client.max_response_bytes)
        return self._decode(
            json.loads(
                body.decode("utf-8", errors="replace"),
                object_hook=provider_fields,
                parse_constant=reject_nonfinite_json_number,
            )
        )

    async def _recover(self, call: Call, identifier: str) -> Output | None:
        if not re.fullmatch("[1-9][0-9]{0,18}", identifier) or int(identifier) >= 1 << 63:
            return None
        try:
            key = await self._credential(call)
        except Exception:
            return None
        try:
            request = self._client.http_client.build_request(
                "GET",
                self._client.base_url + self._path + "/" + identifier,
                headers=self._client._account_headers(key),
            )
            response, _ = await send_traced(self._client.http_client, request)
            try:
                return await self._read_record(response) if response.status_code == 200 else None
            finally:
                await response.aclose()
        except (
            ProviderTransportError,
            BodyTooLargeError,
            httpx.HTTPError,
            ValueError,
            TypeError,
            RecursionError,
            OverflowError,
        ):
            return None

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Validate the payload and dispatch at most one POST, or recover a previously accepted record."""
        empty = self._output_type()

        def fail(kind: FailureKind, message: str) -> MutationAttempt[Output]:
            return MutationAttempt.branch_result("defect", empty, Receipt(), self._failure(kind, message))

        try:
            if not isinstance(input, self._input_type):
                raise ValueError
            payload = _create_payload(input)
        except (TypeError, ValueError, OverflowError):
            return fail(FailureKind.VALIDATION, "Invalid Harvest creation fields")
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except (ValueError, TypeError):
            return fail(FailureKind.LOCAL_DEFECT, "Harvest dispatch checkpoint is unavailable")
        try:
            if call.context is not None and call.context.has_last_heartbeat_value():
                prior_marker = call.context.get_last_heartbeat_value(dict[str, Any])
                if (
                    prior_marker is not None
                    and "state" in prior_marker
                    and "callId" in prior_marker
                    and prior_marker["callId"] != call.id
                ):
                    return MutationAttempt.retry(
                        self._failure(FailureKind.TRANSPORT, "Legacy checkpoint belongs to another creation")
                    )
        except Exception:
            return MutationAttempt.retry(
                self._failure(FailureKind.TRANSPORT, "Cannot read the creation checkpoint")
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                self._failure(FailureKind.TRANSPORT, "Cannot trust the prior create checkpoint")
            )
        identifier = decision.marker.provider_id if decision.marker else ""
        if identifier:
            result = await self._recover(call, identifier)
            if result is not None:
                return MutationAttempt.branch_result("created", result, Receipt())
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(
                empty,
                self._failure(FailureKind.TRANSPORT, "Earlier Harvest creation cannot be confirmed"),
                Receipt(),
            )
        if identifier:
            return MutationAttempt.retry(
                self._failure(FailureKind.TRANSPORT, "Created Harvest record is not visible")
            )
        prior = decision.prior_send_upper_bound

        def unknown(kind: FailureKind, message: str) -> MutationAttempt[Output]:
            failure = self._failure(kind, message)
            if prior + 1 < call.max_sends:
                return MutationAttempt.retry(failure)
            return MutationAttempt.uncertain(empty, failure, Receipt())

        try:
            key = await self._credential(call)
        except Exception:
            if prior:
                return MutationAttempt.retry(
                    self._failure(FailureKind.AUTHENTICATION, "Cannot authenticate an unconfirmed create")
                )
            return fail(FailureKind.AUTHENTICATION, "Invalid Harvest credentials")
        try:
            request = self._client.http_client.build_request(
                "POST",
                self._client.base_url + self._path,
                headers=self._client._account_headers(key),
                json=payload,
            )
        except (ValueError, httpx.HTTPError):
            if prior:
                return MutationAttempt.retry(
                    self._failure(FailureKind.LOCAL_DEFECT, "Cannot build the Harvest create request")
                )
            return fail(FailureKind.LOCAL_DEFECT, "Invalid Harvest request")
        try:
            response, _ = await fence.dispatch(lambda _: send_traced(self._client.http_client, request))
        except (CheckpointError, InsufficientAttemptTimeError, DispatchNotAllowedError):
            return MutationAttempt.retry(
                self._failure(FailureKind.AVAILABILITY, "Harvest dispatch did not start")
            )
        except ProviderTransportError as error:
            if error.provably_not_sent:
                try:
                    await fence.record_can_resend()
                except (CheckpointError, DispatchNotAllowedError):
                    return unknown(FailureKind.TRANSPORT, "Harvest dispatch checkpoint is unavailable")
                return MutationAttempt.retry(
                    self._failure(FailureKind.TRANSPORT, "Harvest request was not sent")
                )
            return unknown(FailureKind.TRANSPORT, "Harvest creation outcome is unknown")
        try:
            status = response.status_code
            if status in (429, 503):
                try:
                    await fence.record_can_resend()
                except (CheckpointError, DispatchNotAllowedError):
                    return MutationAttempt.retry(
                        self._failure(FailureKind.AVAILABILITY, "Cannot checkpoint deferred creation")
                    )
                delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                return MutationAttempt.retry(
                    self._failure(
                        FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                        "Harvest deferred creation",
                    ),
                    delay,
                )
            if status >= 400:
                if (
                    not prior
                    and status in (400, 401, 403, 404, 411, 413, 414, 415, 422)
                    and await is_definite_refusal(response, self._client.max_response_bytes)
                ):
                    try:
                        await fence.record_can_resend()
                    except (CheckpointError, DispatchNotAllowedError):
                        return MutationAttempt.retry(
                            self._failure(FailureKind.AVAILABILITY, "Cannot checkpoint provider rejection")
                        )
                    return MutationAttempt.branch_result(
                        "providerRejected",
                        empty,
                        Receipt(),
                        self._failure(FailureKind.PROVIDER_REJECTION, "Harvest rejected the creation"),
                    )
                return unknown(FailureKind.AVAILABILITY, "Harvest creation outcome is unknown")
            if status != 201:
                return unknown(FailureKind.PROTOCOL, "Unexpected Harvest creation status")
            try:
                result = await self._read_record(response)
            except (BodyTooLargeError, ProviderTransportError):
                return unknown(FailureKind.TRANSPORT, "Harvest creation response was interrupted")
            except (ValueError, TypeError, OverflowError, RecursionError):
                return unknown(FailureKind.PROTOCOL, "Invalid Harvest creation confirmation")
            try:
                await fence.record_provider_id(str(result.id))
            except (CheckpointError, DispatchNotAllowedError):
                # The response confirms acceptance even when its ID cannot be checkpointed.
                pass
            return MutationAttempt.branch_result("created", result, Receipt())
        finally:
            await response.aclose()


def _create_payload(input: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    for field in fields(input):
        name = field.name
        value = getattr(input, name)
        if value is None and field.default is None:
            continue
        if name == "line_items":
            line_type = (
                models.InvoiceLineItemInput
                if isinstance(input, models.CreateInvoiceInput)
                else models.EstimateLineItemInput
            )
            if not isinstance(value, (list, tuple)) or not 1 <= len(value) <= 100:
                raise ValueError
            items = []
            for item in value:
                if not isinstance(item, line_type):
                    raise ValueError
                items.append(_create_payload(item))
            payload[name] = items
            continue
        if not _valid_create_value(name, value):
            raise ValueError
        if name == "email" and isinstance(input, models.CreateUserInput) and not value:
            raise ValueError
        if value == "" and name not in ("bill_by", "budget_by"):
            continue
        payload["expense_category_id" if name == "category_id" else name] = value
    if payload.get("due_date") and payload.get("payment_term") not in (None, "custom"):
        raise ValueError
    if "started_time" in payload and _minutes(payload["started_time"]) >= _minutes(payload["ended_time"]):
        raise ValueError
    return payload


def _minutes(value: str) -> int:
    if not re.fullmatch(r"[0-9]{1,2}:[0-9]{2}", value):
        raise ValueError
    hours, minutes = map(int, value.split(":"))
    if hours > 23 or minutes > 59:
        raise ValueError
    return hours * 60 + minutes


def _valid_create_value(name: str, value: Any) -> bool:
    if name in ("client_id", "category_id"):
        return _positive_id(value)
    if name in ("is_billable", "taxed"):
        return isinstance(value, bool)
    if name == "bill_by":
        return value in ("Project", "Tasks", "People", "none")
    if name == "budget_by":
        return value in ("project", "project_cost", "task", "task_fees", "person", "none")
    if name in ("started_time", "ended_time"):
        return isinstance(value, str) and _minutes(value) >= 0
    if name == "kind":
        return _valid_value("name", value)
    if name == "description":
        return isinstance(value, str) and len(value.encode()) <= 5000
    if name in ("quantity", "hours"):
        return _valid_value("total_cost", value)
    if name == "unit_price":
        return _valid_value("default_hourly_rate", value)
    return _valid_value(name, value)
