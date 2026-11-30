# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bound non-idempotent Close creations and draft sends across Dex attempts."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import partial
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
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
)

from ._records import has_record_id
from ._writes import _definite_refusal, _encode_replacement, _invalid_constant, _raw_fields

if TYPE_CHECKING:
    from .client import Client


class _CloseRecord(Protocol):
    @property
    def id(self) -> str: ...


Input = TypeVar("Input")
Output = TypeVar("Output", bound=_CloseRecord)


@dataclass
class LimitedWrite(Generic[Input, Output]):
    client: "Client"
    contract: MutationDefinition
    input_type: type[Input]
    output_type: type[Output]
    collection: str
    prefix: str
    invalid_input: str
    success: str
    fields: Callable[[Input], dict[str, object]]
    decode: Callable[[object], Output]
    draft_id: Callable[[Input], str] | None = None
    is_sent: Callable[[Output], bool] | None = None

    def definition(self) -> MutationDefinition:
        return self.contract

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        return IdempotencyKey(call_id)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "close", self.contract.operation.operation_id, message)

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _unknown(self, can_resend: bool, kind: FailureKind, message: str) -> MutationAttempt[Output]:
        if can_resend:
            return self._retry(kind, message)
        return MutationAttempt.uncertain(self.output_type(), self._failure(kind, message), Receipt())

    def _branch(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[Output]:
        return MutationAttempt.branch_result(
            branch, self.output_type(), Receipt(), self._failure(kind, message)
        )

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        path = self.collection
        try:
            if not isinstance(input, self.input_type):
                raise ValueError
            if self.draft_id:
                identity = self.draft_id(input)
                if not has_record_id(identity, self.prefix):
                    raise ValueError
                path += identity + "/"
            body = _encode_replacement(self.fields(input))
        except (TypeError, ValueError) as error:
            message = (
                "recipient address is invalid"
                if error.args == ("recipient address is invalid",)
                else self.invalid_input
            )
            return self._branch("defect", FailureKind.VALIDATION, message)
        try:
            fence = Fence(call, timedelta(seconds=45), max_sends=call.max_sends)
        except ValueError:
            return self._branch("defect", FailureKind.LOCAL_DEFECT, "dispatch fence could not be initialized")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.TRANSPORT, "dispatch checkpoint could not be trusted")
        prior = decision.prior_send_upper_bound
        try:
            credential = await self.client.credentials.resolve(call)
            headers = self.client._basic_headers(credential.api_key.reveal())
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            if prior:
                return self._retry(FailureKind.TRANSPORT, "earlier possible write remains unconfirmed")
            return self._branch(
                "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        saved_id = decision.marker.provider_id if decision.marker else ""
        if self.draft_id and prior:
            result = await self._read_back(path, headers)
            if result is not None:
                return result
        elif not self.draft_id and saved_id:
            if not has_record_id(saved_id, self.prefix):
                return self._unknown(False, FailureKind.PROTOCOL, "saved provider identity is invalid")
            result = await self._read_back(path + saved_id + "/", headers)
            if result is not None:
                return result
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._unknown(False, FailureKind.TRANSPORT, "earlier write cannot be confirmed")
        can_resend = prior + 1 < call.max_sends
        try:
            request = self.client.http_client.build_request(
                "PUT" if self.draft_id else "POST",
                self.client.base_url + path,
                headers={**headers, "Content-Type": "application/json"},
                content=body,
            )
            response = await fence.dispatch(partial(self._send, request))
        except (InsufficientAttemptTimeError, CheckpointError):
            return self._retry(FailureKind.AVAILABILITY, "write was not dispatched")
        except ProviderTransportError as error:
            if error.provably_not_sent:
                try:
                    await fence.record_can_resend()
                except Exception:
                    return self._retry(FailureKind.AVAILABILITY, "retry checkpoint unavailable")
                return self._retry(FailureKind.TRANSPORT, "write was not dispatched")
            return self._unknown(can_resend, FailureKind.TRANSPORT, "write outcome is unknown")
        except (TimeoutError, httpx.HTTPError, ValueError):
            return self._unknown(can_resend, FailureKind.TRANSPORT, "write outcome is unknown")
        try:
            return await self._classify(response, fence, prior, can_resend)
        finally:
            await response.aclose()

    async def _send(self, request: httpx.Request, deadline: datetime) -> httpx.Response:
        response, _ = await send_traced(self.client.http_client, request)
        return response

    async def _read_back(self, path: str, headers: dict[str, str]) -> MutationAttempt[Output] | None:
        try:
            request = self.client.http_client.build_request(
                "GET", self.client.base_url + path, headers=headers
            )
            response, _ = await send_traced(self.client.http_client, request)
            try:
                if response.status_code == 404:
                    if self.draft_id:
                        return self._unknown(
                            False, FailureKind.NOT_FOUND, "draft disappeared after an uncertain send"
                        )
                    return None
                if response.status_code != 200:
                    return self._retry(FailureKind.AVAILABILITY, "write read-back unavailable")
                body = await read_bounded_body(response, self.client.max_response_bytes)
                value = self.decode(json.loads(body, parse_constant=_invalid_constant))
            finally:
                await response.aclose()
        except (
            ValueError,
            TypeError,
            RecursionError,
            BodyTooLargeError,
            ProviderTransportError,
            httpx.HTTPError,
        ):
            return self._retry(FailureKind.AVAILABILITY, "write read-back unavailable")
        if self.is_sent and not self.is_sent(value):
            return None
        return MutationAttempt.branch_result(self.success, value, Receipt())

    async def _classify(
        self, response: httpx.Response, fence: Fence, prior: int, can_resend: bool
    ) -> MutationAttempt[Output]:
        status = response.status_code
        if status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return self._retry(FailureKind.AVAILABILITY, "retry checkpoint unavailable")
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            return self._retry(
                FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                "provider did not process write",
                delay,
            )
        if status >= 500 or status == 408:
            return self._unknown(can_resend, FailureKind.AVAILABILITY, "write outcome is unknown")
        accepted = status == 200 or (status == 201 and self.draft_id is None)
        try:
            body = await read_bounded_body(response, self.client.max_response_bytes)
        except (ProviderTransportError, BodyTooLargeError):
            return self._unknown(
                can_resend or not accepted, FailureKind.TRANSPORT, "write response was incomplete"
            )
        if not accepted:
            try:
                refused = _definite_refusal(status, _raw_fields(body))
            except (ValueError, RecursionError):
                refused = False
            if prior or not refused:
                return self._retry(FailureKind.TRANSPORT, "write outcome is unknown")
            try:
                await fence.record_can_resend()
            except Exception:
                return self._retry(FailureKind.AVAILABILITY, "refusal checkpoint unavailable")
            kind = {401: FailureKind.AUTHENTICATION, 403: FailureKind.AUTHORIZATION}.get(
                status, FailureKind.PROVIDER_REJECTION
            )
            return self._branch("providerRejected", kind, f"provider rejected HTTP {status}")
        try:
            value = self.decode(json.loads(body, parse_constant=_invalid_constant))
            if self.is_sent and not self.is_sent(value):
                raise ValueError
        except (ValueError, TypeError, RecursionError):
            return self._unknown(can_resend, FailureKind.PROTOCOL, "provider did not confirm write")
        if self.draft_id is None:
            try:
                await fence.record_provider_id(value.id)
            except Exception:
                # Close already returned the created record.
                pass
        return MutationAttempt.branch_result(self.success, value, Receipt())
