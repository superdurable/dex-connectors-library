# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""RabbitMQ message publication with a persisted send cap."""

import json
from datetime import UTC, datetime
from urllib.parse import quote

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
    parse_retry_after,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.definitions import PUBLISH_MESSAGE_DEFINITION
from .client import Client, _Exchange, _valid_queue_identity
from .models import PublishedMessage, PublishMessageInput


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "rabbitmq", "publishMessage", message)


def _branch(branch: str, kind: FailureKind, message: str) -> MutationAttempt[PublishedMessage]:
    return MutationAttempt.branch_result(branch, PublishedMessage(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[PublishedMessage]:
    return MutationAttempt.retry(_failure(kind, message), delay)


def _unknown(can_resend: bool) -> MutationAttempt[PublishedMessage]:
    failure = _failure(FailureKind.TRANSPORT, "RabbitMQ publish outcome could not be confirmed")
    if can_resend:
        return MutationAttempt.retry(failure)
    return MutationAttempt.uncertain(PublishedMessage(), failure, Receipt())


def _valid_utf8(value: object, limit: int) -> bool:
    try:
        return isinstance(value, str) and len(value.encode("utf-8")) <= limit
    except UnicodeEncodeError:
        return False


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant {value}")


def _field(body: bytes, name: str) -> object:
    try:
        response = json.loads(body.decode("utf-8"), parse_constant=_reject_json_constant)
    except (ValueError, UnicodeDecodeError):
        return None
    if isinstance(response, dict):
        for key in reversed(response):
            if key.lower() == name:
                return response[key]
    return None


class PublishMessageOperation:
    """Publish one UTF-8 payload to a RabbitMQ exchange under a Dex single-dispatch fence."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated publish contract and default send cap."""
        return PUBLISH_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PublishMessageInput) -> IdempotencyKey:
        """Identify the Dex call. RabbitMQ provides no publish deduplication key."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PublishMessageInput) -> MutationAttempt[PublishedMessage]:
        """Publish only while the persisted checkpoint permits another possible send."""
        if (
            not _valid_queue_identity(input.virtual_host)
            or not _valid_queue_identity(input.routing_key)
            or not _valid_utf8(input.exchange, 255)
            or not _valid_utf8(input.payload, 1 << 20)
        ):
            return _branch("defect", FailureKind.VALIDATION, "RabbitMQ publish input is invalid")
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
            decision = await fence.decide()
        except ValueError:
            return _branch("defect", FailureKind.LOCAL_DEFECT, "RabbitMQ dispatch checkpoint is unavailable")
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(FailureKind.AVAILABILITY, "RabbitMQ dispatch checkpoint could not be trusted")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _unknown(False)
        can_resend = decision.prior_send_upper_bound + 1 < call.max_sends
        has_prior_send = decision.prior_send_upper_bound > 0
        authorization = await self.client._authorization(call)
        if authorization is None:
            if has_prior_send:
                return _unknown(can_resend)
            return _branch("defect", FailureKind.AUTHENTICATION, "RabbitMQ credentials are unavailable")
        exchange_path = quote(input.exchange, safe="$&+:=@")
        host_path = quote(input.virtual_host, safe="$&+:=@")
        request = self.client.http_client.build_request(
            "POST",
            f"{self.client.management_url}/api/exchanges/{host_path}/{exchange_path}/publish",
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "Authorization": authorization,
            },
            json={
                "properties": {},
                "routing_key": input.routing_key,
                "payload": input.payload,
                "payload_encoding": "string",
            },
        )

        async def send(_deadline: datetime) -> _Exchange:
            response, _ = await send_traced(self.client.http_client, request)
            try:
                status = response.status_code
                if status in (429, 503):
                    return _Exchange(
                        status=status,
                        retry_after=parse_retry_after(
                            response.headers.get("Retry-After", ""), datetime.now(UTC)
                        ),
                    )
                if status == 408 or status >= 500:
                    return _Exchange(status=status)
                try:
                    body = await read_bounded_body(response, self.client.max_response_bytes)
                except (BodyTooLargeError, ProviderTransportError):
                    body = b""
                return _Exchange(status=status, body=body)
            finally:
                await response.aclose()

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, InsufficientAttemptTimeError):
            return _retry(FailureKind.TRANSPORT, "RabbitMQ message was not sent")
        except ProviderTransportError as error:
            if error.provably_not_sent:
                try:
                    await fence.record_can_resend()
                except Exception:
                    return _unknown(can_resend)
                return _retry(FailureKind.TRANSPORT, "RabbitMQ was unreachable before sending")
            if error.status_code not in (429, 503):
                return _unknown(can_resend)
            response = _Exchange(
                status=error.status_code,
                retry_after=parse_retry_after(
                    error.headers.get("Retry-After", "") if error.headers is not None else "",
                    datetime.now(UTC),
                ),
            )
        except WriteWindowTimeoutError as timeout:
            if timeout.observed_status not in (429, 503):
                return _unknown(can_resend)
            response = _Exchange(status=timeout.observed_status)
        except httpx.HTTPError:
            return _unknown(can_resend)
        if response.status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return _retry(FailureKind.AVAILABILITY, "RabbitMQ retry checkpoint is unavailable")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return _retry(kind, "RabbitMQ did not publish the message", response.retry_after)
        if response.status == 200:
            routed = _field(response.body, "routed")
            if routed is True or (routed is False and not has_prior_send):
                return MutationAttempt.branch_result(
                    "published" if routed else "unroutable", PublishedMessage(routed), Receipt()
                )
        elif response.status in (400, 401, 403, 404, 411, 413, 414, 415, 422):
            reason = _field(response.body, "error")
            if isinstance(reason, str) and reason:
                try:
                    await fence.record_can_resend()
                except Exception:
                    return _retry(FailureKind.AVAILABILITY, "RabbitMQ refusal checkpoint is unavailable")
                if not has_prior_send:
                    return _branch(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        "RabbitMQ rejected the publish request",
                    )
        return _unknown(can_resend)
