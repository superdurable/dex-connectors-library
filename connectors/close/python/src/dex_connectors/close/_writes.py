# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Provider writes whose absolute replacements and deletions are safe to repeat."""

import json
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Generic, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    Mutation,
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

from ._records import has_record_id

if TYPE_CHECKING:
    from .client import Client

Input = TypeVar("Input")
Output = TypeVar("Output")
_REFUSALS = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_EMPTY = {None, "null", "[]", "{}"}


def _invalid_constant(token: str) -> None:
    raise ValueError("invalid JSON number")


def _raw_fields(body: bytes) -> dict[str, str]:
    # Go tests bounds and refusal evidence using the raw JSON bytes of each member.
    source = body.decode("utf-8", errors="replace").strip(" \r\n\t")
    if not source.startswith("{") or not source.endswith("}"):
        raise ValueError
    decoder = json.JSONDecoder(parse_int=str, parse_float=str, parse_constant=_invalid_constant)
    fields: dict[str, str] = {}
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
        fields[key] = source[start:end]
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


def _definite_refusal(status: int, fields: dict[str, str]) -> bool:
    if status not in _REFUSALS or fields.get("success") == "true":
        return False
    if any(fields.get(key) not in _EMPTY for key in ("data", "result", "results")):
        return False
    return any(
        fields.get(key) not in _EMPTY and fields.get(key) != '""'
        for key in ("code", "message", "error", "errors", "errorInfo")
    )


class _RecordWrite(Generic[Input, Output]):
    def __init__(
        self,
        client: "Client",
        definition: MutationDefinition,
        input_type: type[Input],
        empty: Callable[[], Output],
        identify: Callable[[Input], str],
        collection: str,
        prefix: str,
        invalid_input: str,
        replacement: Callable[[Input], dict[str, object]] | None,
        decode: Callable[[str, bytes], Output],
    ) -> None:
        self.client = client
        self._definition = definition
        self.input_type = input_type
        self.empty = empty
        self.identify = identify
        self.collection = collection
        self.prefix = prefix
        self.invalid_input = invalid_input
        self.replacement = replacement
        self.decode = decode

    def definition(self) -> MutationDefinition:
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        return IdempotencyKey(call_id)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "close", self._definition.operation.operation_id, message)

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failed(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[Output]:
        return MutationAttempt.branch_result(branch, self.empty(), Receipt(), self._failure(kind, message))

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        try:
            if not isinstance(input, self.input_type):
                raise ValueError
            identity = self.identify(input)
            if not has_record_id(identity, self.prefix):
                raise ValueError
            body = _encode_replacement(self.replacement(input)) if self.replacement else None
        except (TypeError, ValueError):
            return self._failed("defect", FailureKind.VALIDATION, self.invalid_input)
        prior_attempt = call.context is not None and call.context.attempt > 1
        try:
            credential = await self.client.credentials.resolve(call)
            headers = self.client._basic_headers(credential.api_key.reveal())
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            if prior_attempt:
                return self._retry(FailureKind.TRANSPORT, "an earlier write remains unconfirmed")
            return self._failed(
                "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable or invalid"
            )
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.client.http_client.build_request(
                "DELETE" if body is None else "PUT",
                self.client.base_url + self.collection + identity + "/",
                headers=headers,
                content=body,
            )
        except (httpx.HTTPError, ValueError):
            return self._failed("defect", FailureKind.LOCAL_DEFECT, "request cannot be built")
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return self._retry(FailureKind.TRANSPORT, "provider request failed")
        try:
            return await self._classify(response, identity, prior_attempt)
        finally:
            await response.aclose()

    async def _classify(
        self, response: httpx.Response, identity: str, prior_attempt: bool
    ) -> MutationAttempt[Output]:
        status = response.status_code
        delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
        if status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "provider rate limit", delay)
        if status in (408, 409) or status >= 500:
            return self._retry(FailureKind.AVAILABILITY, "provider temporarily unavailable", delay)
        if status != 200 and (prior_attempt or status not in _REFUSALS):
            return self._retry(FailureKind.TRANSPORT, "provider write outcome is unknown")
        try:
            body = await read_bounded_body(response, self.client.max_response_bytes)
            fields = _raw_fields(body)
        except (BodyTooLargeError, ProviderTransportError, ValueError, RecursionError) as error:
            if status != 200:
                return self._retry(FailureKind.TRANSPORT, "provider write outcome is unknown")
            if isinstance(error, BodyTooLargeError):
                return self._retry(
                    FailureKind.RESPONSE_TOO_LARGE, "provider response exceeded configured limit"
                )
            if isinstance(error, ProviderTransportError):
                return self._retry(FailureKind.TRANSPORT, "provider response was interrupted")
            return self._retry(FailureKind.PROTOCOL, "provider returned unusable JSON")
        if status != 200:
            if not _definite_refusal(status, fields):
                return self._retry(FailureKind.TRANSPORT, "provider write outcome is unknown")
            if status == 404:
                if self.replacement is None:
                    return MutationAttempt.branch_result("deleted", self.decode(identity, b"{}"), Receipt())
                return self._failed("notFound", FailureKind.NOT_FOUND, "provider resource was not found")
            kind = {401: FailureKind.AUTHENTICATION, 403: FailureKind.AUTHORIZATION}.get(
                status, FailureKind.PROVIDER_REJECTION
            )
            return self._failed("providerRejected", kind, f"provider rejected HTTP {status}")
        if fields.get("success") == "false" or any(
            fields.get(key) not in _EMPTY for key in ("error", "errors")
        ):
            return self._retry(FailureKind.PROTOCOL, "provider write response is contradictory")
        try:
            value = self.decode(identity, body)
        except (TypeError, ValueError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "provider returned unusable JSON")
        return MutationAttempt.branch_result(
            "deleted" if self.replacement is None else "updated", value, Receipt()
        )


def _encode_replacement(fields: dict[str, object]) -> bytes:
    encoded = json.dumps(fields, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return (
        encoded.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
        .encode()
    )


def deletion(
    client: "Client",
    definition: MutationDefinition,
    input_type: type[Input],
    output_type: type[Output],
    identify: Callable[[Input], str],
    collection: str,
    prefix: str,
    invalid_input: str,
    deleted: Callable[[str], Output],
) -> Mutation[Input, Output]:
    return _RecordWrite(
        client,
        definition,
        input_type,
        output_type,
        identify,
        collection,
        prefix,
        invalid_input,
        None,
        lambda identity, body: deleted(identity),
    )


def update(
    client: "Client",
    definition: MutationDefinition,
    input_type: type[Input],
    output_type: type[Output],
    identify: Callable[[Input], str],
    collection: str,
    prefix: str,
    invalid_input: str,
    replacement: Callable[[Input], dict[str, object]],
    decode: Callable[[object], Output],
) -> Mutation[Input, Output]:
    return _RecordWrite(
        client,
        definition,
        input_type,
        output_type,
        identify,
        collection,
        prefix,
        invalid_input,
        replacement,
        lambda identity, body: decode(json.loads(body, parse_constant=_invalid_constant)),
    )
