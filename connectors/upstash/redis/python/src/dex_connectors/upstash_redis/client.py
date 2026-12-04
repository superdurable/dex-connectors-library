# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Upstash Redis commands with Go-compatible outcomes."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import partial
from typing import TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    DELETE_KEY_DEFINITION,
    GET_INFO_DEFINITION,
    GET_KEY_DEFINITION,
    GET_LIST_LENGTH_DEFINITION,
    LIST_KEYS_DEFINITION,
    PUBLISH_MESSAGE_DEFINITION,
    PUSH_LIST_ITEM_DEFINITION,
    SET_KEY_DEFINITION,
)
from .models import (
    DatabaseInfo,
    DeleteKeyInput,
    GetInfoInput,
    GetKeyInput,
    GetListLengthInput,
    KeyDeletion,
    KeyList,
    KeyLookup,
    KeyWrite,
    ListKeysInput,
    ListLength,
    ListPush,
    MessagePublication,
    PublishMessageInput,
    PushListItemInput,
    SetKeyInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One provider response or local failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "upstash-redis", "getKey", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[KeyLookup]:
    return QueryAttempt.branch_result(branch, KeyLookup(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[KeyLookup]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve a REST token for each command."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Upstash configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Upstash request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_key(self) -> GetKeyOperation:
        """Bind the getKey Query to this client."""
        return GetKeyOperation(self)

    def set_key(self) -> SetKeyOperation:
        """Replace a Redis string with an optional absolute expiration."""
        return SetKeyOperation(self)

    def delete_key(self) -> DeleteKeyOperation:
        """Remove a Redis key and report whether it existed."""
        return DeleteKeyOperation(self)

    def list_keys(self) -> ListKeysOperation:
        """List Redis keys matching a glob pattern."""
        return ListKeysOperation(self)

    def get_list_length(self) -> GetListLengthOperation:
        """Read the number of elements in a Redis list."""
        return GetListLengthOperation(self)

    def get_info(self) -> GetInfoOperation:
        """Read the Redis INFO report."""
        return GetInfoOperation(self)

    def push_list_item(self) -> PushListItemOperation:
        """Push a string onto one end of a Redis list."""
        return PushListItemOperation(self)

    def publish_message(self) -> PublishMessageOperation:
        """Publish a Redis message and return the subscriber count."""
        return PublishMessageOperation(self)

    async def aclose(self) -> None:
        """Close an owned HTTP transport after Worker shutdown."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _command(
        self, call: Call, arguments: list[str | int], deadline: datetime | None = None
    ) -> _Exchange:
        try:
            credentials = await self.credentials.resolve(call)
            token = credentials.rest_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError, ReauthorizationRequiredError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(token):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "POST",
                self.base_url + "/",
                json=arguments,
                headers={"Accept": "application/json", "Authorization": "Bearer " + token},
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            if token.encode() in body:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="credential")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetKeyOperation:
    """Read a Redis string and distinguish a missing key."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_KEY_DEFINITION

    async def invoke(self, call: Call, input: GetKeyInput) -> QueryAttempt[KeyLookup]:
        """Execute one command and classify provider outcomes."""
        if (
            not isinstance(input, GetKeyInput)
            or not input.key
            or len(input.key.encode()) > 512
            or "\x00" in input.key
        ):
            return _branch("defect", FailureKind.VALIDATION, "Redis key is invalid")
        exchange = await self.client._command(call, ["GET", input.key])
        if exchange.error == "credential":
            return _branch("defect", FailureKind.AUTHENTICATION, "Upstash token is unavailable or invalid")
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Upstash request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Upstash rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Upstash is temporarily unavailable", exchange.retry_after
            )
        if exchange.status != 200:
            return _branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Upstash rejected HTTP {exchange.status}"
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Upstash response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Upstash response was interrupted")
        try:
            value = json.loads(exchange.body)
        except (ValueError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Upstash returned invalid JSON")
        if not isinstance(value, dict) or len(value) != 1:
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Upstash returned invalid JSON")
        if isinstance(value.get("error"), str):
            return _branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Upstash rejected the GET command"
            )
        if "result" not in value or (value["result"] is not None and not isinstance(value["result"], str)):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Upstash returned invalid JSON")
        if value["result"] is None:
            return QueryAttempt.branch_result("missing", KeyLookup(key=input.key), Receipt())
        return QueryAttempt.branch_result(
            "found", KeyLookup(key=input.key, value=value["result"], exists=True), Receipt()
        )


class SetKeyOperation:
    """Replace a Redis string with an optional absolute expiration."""

    def __init__(self, client: Client) -> None:
        """Bind a provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated safe Mutation contract."""
        return SET_KEY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SetKeyInput) -> IdempotencyKey:
        """Keep the call identity stable across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: SetKeyInput) -> MutationAttempt[KeyWrite]:
        """Send SET with EXAT only when a positive absolute timestamp is given."""
        operation = "setKey"
        expires = input.expire_at_unix_seconds
        if not _valid_key(input.key) or not _is_utf8(input.value) or not 0 <= expires <= _MAX_INT64:
            return _mutation_failure(
                operation,
                KeyWrite(),
                "defect",
                FailureKind.VALIDATION,
                "Redis key, value, or lifetime is invalid",
            )
        arguments: list[str | int] = ["SET", input.key, input.value]
        if expires > 0:
            arguments.extend(["EXAT", expires])
        return await _safe_mutation(
            self.client, call, operation, arguments, "set", KeyWrite(), partial(_set_output, input.key)
        )


class DeleteKeyOperation:
    """Remove a Redis key and report whether it existed at dispatch."""

    def __init__(self, client: Client) -> None:
        """Bind a provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated safe Mutation contract."""
        return DELETE_KEY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteKeyInput) -> IdempotencyKey:
        """Keep the call identity stable across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteKeyInput) -> MutationAttempt[KeyDeletion]:
        """Dispatch DEL for one exact key."""
        operation = "deleteKey"
        if not _valid_key(input.key):
            return _mutation_failure(
                operation, KeyDeletion(), "defect", FailureKind.VALIDATION, "Redis key is invalid"
            )
        return await _safe_mutation(
            self.client,
            call,
            operation,
            ["DEL", input.key],
            "deleted",
            KeyDeletion(),
            partial(_delete_output, input.key),
        )


class ListKeysOperation:
    """List Redis keys matching a glob pattern."""

    def __init__(self, client: Client) -> None:
        """Bind a provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_KEYS_DEFINITION

    async def invoke(self, call: Call, input: ListKeysInput) -> QueryAttempt[KeyList]:
        """Run a bounded KEYS lookup, using * for an empty pattern."""
        operation = "listKeys"
        pattern = input.pattern or "*"
        if not _valid_key(pattern):
            return _query_failure(
                operation, KeyList(), "defect", FailureKind.VALIDATION, "Redis pattern is invalid"
            )
        return await _query(self.client, call, operation, ["KEYS", pattern], "listed", KeyList(), _key_list)


class GetListLengthOperation:
    """Read the number of elements in a Redis list."""

    def __init__(self, client: Client) -> None:
        """Bind a provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_LIST_LENGTH_DEFINITION

    async def invoke(self, call: Call, input: GetListLengthInput) -> QueryAttempt[ListLength]:
        """Run LLEN and return zero for a missing list."""
        operation = "getListLength"
        if not _valid_key(input.key):
            return _query_failure(
                operation, ListLength(), "defect", FailureKind.VALIDATION, "Redis key is invalid"
            )
        return await _query(
            self.client,
            call,
            operation,
            ["LLEN", input.key],
            "found",
            ListLength(),
            partial(_list_length, input.key),
        )


class GetInfoOperation:
    """Read the bounded Redis INFO report."""

    def __init__(self, client: Client) -> None:
        """Bind a provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_INFO_DEFINITION

    async def invoke(self, call: Call, input: GetInfoInput) -> QueryAttempt[DatabaseInfo]:
        """Run INFO and return the report text."""
        return await _query(self.client, call, "getInfo", ["INFO"], "found", DatabaseInfo(), _database_info)


class PushListItemOperation:
    """Push a string onto a Redis list with a bounded number of sends."""

    def __init__(self, client: Client) -> None:
        """Bind a provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated limited Mutation contract."""
        return PUSH_LIST_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PushListItemInput) -> IdempotencyKey:
        """Identify one logical push across execution attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PushListItemInput) -> MutationAttempt[ListPush]:
        """Push to the right by default or to the left when selected."""
        operation = "pushListItem"
        if (
            not _valid_key(input.key)
            or not _is_utf8(input.value)
            or input.direction not in ("", "left", "right")
        ):
            return _mutation_failure(
                operation,
                ListPush(),
                "defect",
                FailureKind.VALIDATION,
                "Redis key, value, or direction is invalid",
            )
        command = "LPUSH" if input.direction == "left" else "RPUSH"
        return await _limited_mutation(
            self.client,
            call,
            operation,
            [command, input.key, input.value],
            "pushed",
            ListPush(),
            partial(_pushed_list, input.key),
        )


class PublishMessageOperation:
    """Publish one Redis message with a bounded number of sends."""

    def __init__(self, client: Client) -> None:
        """Bind a provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated limited Mutation contract."""
        return PUBLISH_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PublishMessageInput) -> IdempotencyKey:
        """Identify one logical publication across execution attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PublishMessageInput) -> MutationAttempt[MessagePublication]:
        """Publish to the exact channel and return the Redis subscriber count."""
        operation = "publishMessage"
        if not _valid_key(input.channel) or not _is_utf8(input.message):
            return _mutation_failure(
                operation,
                MessagePublication(),
                "defect",
                FailureKind.VALIDATION,
                "Redis channel or message is invalid",
            )
        return await _limited_mutation(
            self.client,
            call,
            operation,
            ["PUBLISH", input.channel, input.message],
            "published",
            MessagePublication(),
            partial(_publication, input.channel),
        )


Output = TypeVar("Output")
_MAX_INT64 = (1 << 63) - 1
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


async def _query(
    client: Client,
    call: Call,
    operation: str,
    arguments: list[str | int],
    success: str,
    empty: Output,
    decode: Callable[[object], Output],
) -> QueryAttempt[Output]:
    response = await client._command(call, arguments)
    if response.error == "credential":
        return _query_failure(
            operation, empty, "defect", FailureKind.AUTHENTICATION, "Upstash token is unavailable"
        )
    retry_kind = _transient_status(response.status)
    if retry_kind:
        return QueryAttempt.retry(_command_failure(operation, retry_kind), response.retry_after)
    if response.error and response.error != "too_large":
        return QueryAttempt.retry(_command_failure(operation, FailureKind.TRANSPORT))
    if response.status != 200:
        return _query_failure(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Upstash rejected HTTP {response.status}",
        )
    if response.error == "too_large":
        return _query_failure(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Upstash response exceeded the configured limit",
        )
    document = _document(response.body)
    if _is_rejection(document):
        return _query_failure(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            "Upstash rejected the Redis command",
        )
    try:
        return QueryAttempt.branch_result(success, decode(_result(document)), Receipt())
    except ValueError:
        return _query_failure(
            operation,
            empty,
            "invalidResponse",
            FailureKind.PROTOCOL,
            "Upstash returned an invalid Redis result",
        )


async def _safe_mutation(
    client: Client,
    call: Call,
    operation: str,
    arguments: list[str | int],
    success: str,
    empty: Output,
    decode: Callable[[object], Output],
) -> MutationAttempt[Output]:
    response = await client._command(call, arguments)
    if response.error == "credential":
        if response.status:
            return _mutation_retry(operation, FailureKind.PROTOCOL)
        return _mutation_failure(
            operation, empty, "defect", FailureKind.AUTHENTICATION, "Upstash token is unavailable"
        )
    retry_kind = _transient_status(response.status)
    if retry_kind:
        return _mutation_retry(operation, retry_kind, response.retry_after)
    if response.error and response.error != "too_large":
        return _mutation_retry(operation, FailureKind.TRANSPORT)
    document = _document(response.body)
    if response.status != 200:
        if response.status in _REFUSAL_STATUSES and _is_rejection(document):
            return _mutation_failure(
                operation,
                empty,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Upstash rejected HTTP {response.status}",
            )
        return _mutation_retry(operation, FailureKind.AVAILABILITY, response.retry_after)
    if response.error == "too_large":
        return _mutation_retry(operation, FailureKind.RESPONSE_TOO_LARGE)
    if _is_rejection(document):
        return _mutation_failure(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            "Upstash rejected the Redis command",
        )
    return _mutation_result(operation, success, document, decode)


async def _limited_mutation(
    client: Client,
    call: Call,
    operation: str,
    arguments: list[str | int],
    success: str,
    empty: Output,
    decode: Callable[[object], Output],
) -> MutationAttempt[Output]:
    try:
        fence = Fence(call, timedelta(seconds=30), max_sends=call.max_sends)
    except ValueError:
        return _mutation_failure(
            operation,
            empty,
            "defect",
            FailureKind.LOCAL_DEFECT,
            "Redis dispatch fence could not be initialized",
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _mutation_retry(operation, FailureKind.AVAILABILITY)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(
            empty,
            _command_failure(
                operation,
                FailureKind.TRANSPORT,
                "Redis command may have taken effect but could not be confirmed",
            ),
            Receipt(),
        )
    try:
        response = await fence.dispatch(partial(client._command, call, arguments))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, WriteWindowTimeoutError):
        return _mutation_retry(operation, FailureKind.AVAILABILITY)
    if response.status in (429, 503):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY)
        kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
        return _mutation_retry(operation, kind, response.retry_after)
    if response.error or response.status == 408 or response.status >= 500:
        return _mutation_retry(operation, FailureKind.AVAILABILITY, response.retry_after)
    document = _document(response.body)
    if response.status == 200:
        is_refusal = _is_rejection(document)
    else:
        fields = {key.casefold(): value for key, value in document.items()}
        message = fields.get("error")
        is_refusal = (
            response.status in _REFUSAL_STATUSES
            and isinstance(message, str)
            and bool(message.strip())
            and "id" not in fields
            and "result" not in fields
        )
        if not is_refusal:
            return _mutation_retry(operation, FailureKind.AVAILABILITY)
    if is_refusal:
        if decision.prior_send_upper_bound:
            return _mutation_retry(operation, FailureKind.AVAILABILITY)
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY)
        return _mutation_failure(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            "Upstash rejected the Redis command",
        )
    return _mutation_result(operation, success, document, decode)


def _mutation_result(
    operation: str, success: str, document: dict[str, object], decode: Callable[[object], Output]
) -> MutationAttempt[Output]:
    try:
        return MutationAttempt.branch_result(success, decode(_result(document)), Receipt())
    except ValueError:
        return _mutation_retry(operation, FailureKind.PROTOCOL)


def _transient_status(status: int) -> FailureKind | None:
    if status == 429:
        return FailureKind.RATE_LIMIT
    if status == 408 or status >= 500:
        return FailureKind.AVAILABILITY
    return None


def _document(body: bytes) -> dict[str, object]:
    try:
        document: object = json.loads(body)
    except (UnicodeError, ValueError):
        return {}
    return document if isinstance(document, dict) else {}


def _result(document: dict[str, object]) -> object:
    if len(document) != 1 or "result" not in document:
        raise ValueError
    return document["result"]


def _is_rejection(document: dict[str, object]) -> bool:
    message = document.get("error")
    return len(document) == 1 and isinstance(message, str) and bool(message.strip())


def _valid_key(value: str) -> bool:
    return bool(value) and "\0" not in value and _is_utf8(value) and len(value.encode()) <= 512


def _is_utf8(value: str) -> bool:
    try:
        value.encode()
    except UnicodeEncodeError:
        return False
    return True


def _redis_integer(value: object, minimum: int = 0, maximum: int = _MAX_INT64) -> int:
    if value is None:
        value = 0
    if not isinstance(value, int) or isinstance(value, bool) or not minimum <= value <= maximum:
        raise ValueError
    return value


def _set_output(key: str, result: object) -> KeyWrite:
    if result != "OK":
        raise ValueError
    return KeyWrite(key)


def _delete_output(key: str, result: object) -> KeyDeletion:
    return KeyDeletion(key, _redis_integer(result, maximum=1) == 1)


def _key_list(result: object) -> KeyList:
    if not isinstance(result, list):
        raise ValueError
    keys = []
    for item in result:
        if item is None:
            item = ""
        if not isinstance(item, str):
            raise ValueError
        keys.append(item)
    return KeyList(tuple(keys))


def _database_info(result: object) -> DatabaseInfo:
    if result is None:
        result = ""
    if not isinstance(result, str):
        raise ValueError
    return DatabaseInfo(result)


def _list_length(key: str, result: object) -> ListLength:
    return ListLength(key, _redis_integer(result))


def _pushed_list(key: str, result: object) -> ListPush:
    return ListPush(key, _redis_integer(result, minimum=1))


def _publication(channel: str, result: object) -> MessagePublication:
    return MessagePublication(channel, _redis_integer(result))


def _command_failure(
    operation: str, kind: FailureKind, message: str = "Upstash command could not be completed"
) -> Failure:
    return Failure(kind, "upstash-redis", operation, message)


def _query_failure(
    operation: str, value: Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _command_failure(operation, kind, message))


def _mutation_failure(
    operation: str, value: Output, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, value, Receipt(), _command_failure(operation, kind, message))


def _mutation_retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_command_failure(operation, kind), delay)
