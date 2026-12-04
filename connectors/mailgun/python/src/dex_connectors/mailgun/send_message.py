# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Queue Mailgun messages with durable, bounded dispatch."""

import base64
import json
import re
from dataclasses import replace
from datetime import UTC, datetime
from functools import partial
from typing import TYPE_CHECKING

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
    is_header_safe_credential,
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

from ._generated.definitions import SEND_MESSAGE_DEFINITION
from ._generated.models import SendMessageInput, SentMessage

if TYPE_CHECKING:
    from .client import Client


class _CredentialUnavailable(Exception):
    pass


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "mailgun", "sendMessage", message)


def _valid_address(address: str) -> bool:
    return bool(
        address
        and len(address.encode()) <= 254
        and "@" in address
        and not any(c in address for c in "\r\n<>")
        and not re.search(r"^[^\S\x1c-\x1f]|[^\S\x1c-\x1f]$", address)
    )


def _message_fields(message: SendMessageInput) -> list[tuple[str, tuple[None, str]]]:
    if (
        not re.fullmatch(r"[A-Za-z0-9](?:[a-zA-Z0-9.-]{0,251}[a-zA-Z0-9])?", message.domain_name)
        or ".." in message.domain_name
        or not _valid_address(message.from_)
        or not message.to
        or len(message.to) > 1000
        or not 0 < len(message.subject.encode()) <= 998
        or not re.search(r"[\S\x1c-\x1f]", message.subject)
        or "\r" in message.subject
        or "\n" in message.subject
        or not (message.text or message.html)
    ):
        raise ValueError("invalid message")
    fields = [("from", message.from_), ("subject", message.subject)]
    for name, addresses in (("to", message.to), ("cc", message.cc), ("bcc", message.bcc)):
        for address in addresses or ():
            if not _valid_address(address):
                raise ValueError("invalid recipient")
            fields.append((name, address))
    if message.reply_to:
        if not _valid_address(message.reply_to):
            raise ValueError("invalid reply address")
        fields.append(("h:Reply-To", message.reply_to))
    fields.extend((name, value) for name, value in (("text", message.text), ("html", message.html)) if value)
    for tag in message.tags or ():
        if not 0 < len(tag.encode()) <= 128 or "\r" in tag or "\n" in tag:
            raise ValueError("invalid message tag")
        fields.append(("o:tag", tag))
    for header in message.custom_headers or ():
        if (
            not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]{0,98}", header.name)
            or len(header.value.encode()) > 998
            or "\r" in header.value
            or "\n" in header.value
        ):
            raise ValueError("invalid message header")
        fields.append(("h:" + header.name, header.value))
    return [(name, (None, value)) for name, value in fields]


def _confirmed_id(body: bytes) -> str:
    identity = ""
    for name, raw in _response_members(body):
        if name.lower() == "id" and raw != "null":
            if not raw.startswith('"'):
                raise ValueError("invalid message identity")
            identity = json.loads(raw)
    if not (
        3 <= len(identity.encode()) <= 255
        and identity.startswith("<")
        and identity.endswith(">")
        and "\r" not in identity
        and "\n" not in identity
    ):
        raise ValueError("missing message identity")
    return identity


def _invalid_constant(token: str) -> None:
    raise ValueError("invalid JSON number")


def _response_members(body: bytes) -> list[tuple[str, str]]:
    # Go tests bounds and refusal evidence using the raw JSON bytes of each member.
    source = body.decode("utf-8", errors="replace").strip(" \r\n\t")
    if not source.startswith("{") or not source.endswith("}"):
        raise ValueError
    decoder = json.JSONDecoder(parse_int=str, parse_float=str, parse_constant=_invalid_constant)
    fields: list[tuple[str, str]] = []
    index = _skip_space(source, 1)
    if index == len(source) - 1:
        return fields
    while index < len(source):
        if source[index] != '"':
            raise ValueError
        key, index = decoder.raw_decode(source, index)
        index = _skip_space(source, index)
        if source[index : index + 1] != ":":
            raise ValueError
        start = _skip_space(source, index + 1)
        _, end = decoder.raw_decode(source, start)
        fields.append((key, source[start:end]))
        index = _skip_space(source, end)
        if index == len(source) - 1:
            return fields
        if source[index : index + 1] != ",":
            raise ValueError
        index = _skip_space(source, index + 1)
    raise ValueError


def _skip_space(source: str, index: int) -> int:
    while index < len(source) and source[index] in " \r\n\t":
        index += 1
    return index


def _definite_refusal(status: int, body: bytes) -> bool:
    if status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        fields = dict(_response_members(body))
    except (ValueError, RecursionError):
        return False
    if any(fields.get(key) == "true" for key in ("success", "accepted")):
        return False
    if any(fields.get(key) not in (None, "null", "{}") for key in ("id", "content", "data")):
        return False
    return any(
        fields.get(key) not in (None, "null", '""', "[]", "{}") for key in ("error", "errors", "message")
    )


class SendMessageOperation:
    """Send one message and retain its confirmed provider identity across attempts."""

    def __init__(self, client: "Client") -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mailgun send contract."""
        return SEND_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SendMessageInput) -> IdempotencyKey:
        """Correlate Dex attempts by call ID. Mailgun does not deduplicate this value."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: SendMessageInput) -> MutationAttempt[SentMessage]:
        """Queue a validated message or report its bounded retry decision."""
        empty = SentMessage()
        try:
            fields = _message_fields(input)
        except (ValueError, AttributeError, TypeError):
            return MutationAttempt.branch_result(
                "defect", empty, Receipt(), _failure(FailureKind.VALIDATION, "Invalid message")
            )
        try:
            fence = Fence(
                call, SEND_MESSAGE_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return MutationAttempt.branch_result(
                "defect", empty, Receipt(), _failure(FailureKind.LOCAL_DEFECT, "Invalid dispatch checkpoint")
            )
        decision = await fence.decide()
        receipt = Receipt(call_id=call.id, provider="mailgun")
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(_failure(FailureKind.TRANSPORT, "Send checkpoint cannot be trusted"))
        saved_id = decision.marker.provider_id if decision.marker else ""
        if saved_id:
            return MutationAttempt.branch_result(
                "sent", SentMessage(id=saved_id), replace(receipt, provider_object_id=saved_id)
            )
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(
                empty, _failure(FailureKind.TRANSPORT, "Message may already be queued"), receipt
            )
        prior = decision.prior_send_upper_bound
        try:
            status, delay, body, oversized = await fence.dispatch(
                partial(self._dispatch, call, input.domain_name, fields)
            )
        except (InsufficientAttemptTimeError, CheckpointError):
            return MutationAttempt.retry(_failure(FailureKind.AVAILABILITY, "Send checkpoint unavailable"))
        except _CredentialUnavailable:
            failure = _failure(FailureKind.AUTHENTICATION, "Mailgun credentials unavailable")
            if prior:
                return MutationAttempt.uncertain(empty, failure, receipt)
            return MutationAttempt.branch_result("defect", empty, receipt, failure)
        except ProviderTransportError as error:
            if error.provably_not_sent:
                try:
                    await fence.record_can_resend()
                except Exception:
                    return MutationAttempt.retry(
                        _failure(FailureKind.AVAILABILITY, "Retry checkpoint unavailable")
                    )
                return MutationAttempt.retry(
                    _failure(FailureKind.TRANSPORT, "Mailgun send did not reach the provider")
                )
            status, delay, body, oversized = 0, 0.0, b"", False
        except (httpx.HTTPError, TimeoutError, ValueError):
            status, delay, body, oversized = 0, 0.0, b"", False
        if status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return MutationAttempt.retry(
                    _failure(FailureKind.AVAILABILITY, "Retry checkpoint unavailable")
                )
            return MutationAttempt.retry(
                _failure(
                    FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                    "Send temporarily refused",
                ),
                delay,
            )
        if oversized:
            return MutationAttempt.retry(
                _failure(FailureKind.RESPONSE_TOO_LARGE, "Send response exceeded the limit")
            )
        if status in (200, 202):
            try:
                identity = _confirmed_id(body)
            except (ValueError, RecursionError):
                failure = _failure(FailureKind.PROTOCOL, "Unconfirmed message ID")
                delay = 0
            else:
                try:
                    await fence.record_provider_id(identity)
                except Exception:
                    return MutationAttempt.retry(
                        _failure(FailureKind.AVAILABILITY, "Message ID checkpoint unavailable")
                    )
                return MutationAttempt.branch_result(
                    "sent", SentMessage(id=identity), replace(receipt, provider_object_id=identity)
                )
        elif _definite_refusal(status, body):
            failure = _failure(FailureKind.PROVIDER_REJECTION, "Mailgun rejected the message")
            if prior:
                return MutationAttempt.uncertain(empty, failure, receipt)
            try:
                await fence.record_can_resend()
            except Exception:
                return MutationAttempt.retry(
                    _failure(FailureKind.AVAILABILITY, "Rejection checkpoint unavailable")
                )
            return MutationAttempt.branch_result("providerRejected", empty, receipt, failure)
        else:
            failure = _failure(FailureKind.TRANSPORT, "Message delivery unconfirmed")
        if prior + 1 < call.max_sends:
            return MutationAttempt.retry(failure, delay)
        return MutationAttempt.uncertain(empty, failure, receipt)

    async def _dispatch(
        self, call: Call, domain: str, fields: list[tuple[str, tuple[None, str]]], deadline: datetime
    ) -> tuple[int, float, bytes, bool]:
        try:
            credentials = await self._client.credentials.resolve(call)
            key = credentials.api_key.reveal()
            if not is_header_safe_credential(key):
                raise ValueError
        except (ValueError, LookupError, OSError, AttributeError, ReauthorizationRequiredError) as error:
            raise _CredentialUnavailable from error
        request = self._client.http_client.build_request(
            "POST",
            self._client.base_url + "/v3/" + domain + "/messages",
            headers={
                "Accept": "application/json",
                "Authorization": "Basic " + base64.b64encode(("api:" + key).encode()).decode(),
            },
            files=fields,
        )
        response, _ = await send_traced(self._client.http_client, request)
        try:
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self._client.max_response_bytes)
            except BodyTooLargeError:
                return response.status_code, delay, b"", True
            except (ProviderTransportError, httpx.HTTPError):
                return response.status_code if response.status_code in (429, 503) else 0, delay, b"", False
            return response.status_code, delay, body, False
        finally:
            await response.aclose()
