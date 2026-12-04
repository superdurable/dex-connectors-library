# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""OpenAI stored conversation and file operations."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.definitions import (
    CREATE_CONVERSATION_DEFINITION,
    DELETE_CONVERSATION_DEFINITION,
    DELETE_FILE_DEFINITION,
    DELETE_RESPONSE_DEFINITION,
    LIST_FILES_DEFINITION,
    RETRIEVE_CONVERSATION_DEFINITION,
    UPDATE_CONVERSATION_DEFINITION,
)
from .client import Client, _retry_after_seconds, openai_failure, response_receipt
from .models import (
    Conversation,
    ConversationIDRequest,
    ConversationMessage,
    CreateConversationRequest,
    DeletedResponse,
    DeleteResponseRequest,
    File,
    FileIDRequest,
    FilePage,
    ListFilesRequest,
    UpdateConversationRequest,
)
from .wire import is_safe_response_id


class DeleteResponseOperation:
    """Delete a stored OpenAI response."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_RESPONSE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteResponseRequest) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteResponseRequest) -> MutationAttempt[DeletedResponse]:
        """Delete a stored OpenAI response."""
        return await _delete(self._client, call, "deleteResponse", "responses", input.response_id)


class CreateConversationOperation:
    """Create an OpenAI conversation with optional messages and labels."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CREATE_CONVERSATION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateConversationRequest) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateConversationRequest) -> MutationAttempt[Conversation]:
        """Create an OpenAI conversation with optional messages and labels."""
        return await _create_conversation(self._client, call, input)


class RetrieveConversationOperation:
    """Read one stored OpenAI conversation."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return RETRIEVE_CONVERSATION_DEFINITION

    async def invoke(self, call: Call, input: ConversationIDRequest) -> QueryAttempt[Conversation]:
        """Read one stored OpenAI conversation."""
        return await _retrieve_conversation(self._client, call, input)


class UpdateConversationOperation:
    """Replace the labels on a stored OpenAI conversation."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return UPDATE_CONVERSATION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateConversationRequest) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateConversationRequest) -> MutationAttempt[Conversation]:
        """Replace the labels on a stored OpenAI conversation."""
        return await _update_conversation(self._client, call, input)


class DeleteConversationOperation:
    """Delete a stored OpenAI conversation."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_CONVERSATION_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ConversationIDRequest) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: ConversationIDRequest) -> MutationAttempt[DeletedResponse]:
        """Delete a stored OpenAI conversation."""
        return await _delete(
            self._client,
            call,
            "deleteConversation",
            "conversations",
            input.conversation_id,
            "conversation.deleted",
        )


class ListFilesOperation:
    """List one bounded page of OpenAI file metadata."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_FILES_DEFINITION

    async def invoke(self, call: Call, input: ListFilesRequest) -> QueryAttempt[FilePage]:
        """List one bounded page of OpenAI file metadata."""
        return await _list_files(self._client, call, input)


class DeleteFileOperation:
    """Delete a stored OpenAI file."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_FILE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: FileIDRequest) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: FileIDRequest) -> MutationAttempt[DeletedResponse]:
        """Delete a stored OpenAI file."""
        return await _delete(self._client, call, "deleteFile", "files", input.file_id, "file")


Output = TypeVar("Output")
_FILE_PURPOSES = frozenset(
    (
        "",
        "assistants",
        "assistants_output",
        "batch",
        "batch_output",
        "fine-tune",
        "fine-tune-results",
        "vision",
        "user_data",
    )
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    headers: httpx.Headers | None = None
    body: Any = None
    request_failure: Failure | None = None
    read_failure: FailureKind | None = None

    def retry_after(self) -> float:
        return _retry_after_seconds(self.headers) if self.headers is not None else 0

    def receipt(self, call: Call, provider_id: str = "") -> Receipt:
        request_id = self.headers.get("X-Request-Id", "") if self.headers is not None else ""
        return response_receipt(call, request_id, self.headers, provider_id)


async def _exchange(client: Client, call: Call, method: str, path: str, payload: Any = None) -> _Exchange:
    request = await client.build_request(call, method, path, "", payload)
    if isinstance(request, Failure):
        return _Exchange(request_failure=request)
    try:
        response, _ = await send_traced(client.http_client, request)
    except ProviderTransportError:
        return _Exchange(read_failure=FailureKind.TRANSPORT)
    try:
        status, headers = response.status_code, response.headers
        if call.operation.operation_id == "deleteResponse" and _transient_status(status):
            return _Exchange(status, headers)
        try:
            data = await read_bounded_body(response, client.max_response_bytes)
        except BodyTooLargeError:
            return _Exchange(status, headers, read_failure=FailureKind.RESPONSE_TOO_LARGE)
        except ProviderTransportError:
            return _Exchange(status, headers, read_failure=FailureKind.TRANSPORT)
        try:
            body = json.loads(data)
        except ValueError:
            body = None
        if method != "GET" and 200 <= status < 300 and _has_write_error(body):
            return _Exchange(status, headers, read_failure=FailureKind.PROTOCOL)
        return _Exchange(status, headers, body)
    finally:
        await response.aclose()


async def _retrieve_conversation(
    client: Client,
    call: Call,
    input: ConversationIDRequest,
) -> QueryAttempt[Conversation]:
    operation = "retrieveConversation"
    identifier = input.conversation_id
    if not is_safe_response_id(identifier):
        return _query_branch(
            operation,
            "defect",
            Conversation(metadata={}),
            FailureKind.VALIDATION,
            "conversation ID is invalid",
        )
    exchange = await _exchange(client, call, "GET", f"/conversations/{identifier}")
    if exchange.request_failure is not None:
        return QueryAttempt.branch_result(
            "defect", Conversation(metadata={}), Receipt(), exchange.request_failure
        )
    if exchange.read_failure:
        return QueryAttempt.retry(
            openai_failure(FailureKind.TRANSPORT, operation, "provider response could not be read")
        )
    if _transient_status(exchange.status):
        return QueryAttempt.retry(
            openai_failure(FailureKind.AVAILABILITY, operation, "provider is unavailable"),
            exchange.retry_after(),
        )
    receipt = exchange.receipt(call, identifier)
    if exchange.status == 404:
        return _query_branch(
            operation,
            "notFound",
            Conversation(metadata={}),
            FailureKind.NOT_FOUND,
            "conversation was not found",
            receipt,
        )
    if exchange.status != 200:
        return _query_branch(
            operation,
            "providerRejected",
            Conversation(metadata={}),
            FailureKind.PROVIDER_REJECTION,
            "provider rejected conversation lookup",
            receipt,
        )
    conversation = _decode_conversation(exchange.body, identifier)
    if conversation is None:
        return _query_branch(
            operation,
            "invalidResponse",
            Conversation(metadata={}),
            FailureKind.PROTOCOL,
            "provider returned invalid conversation",
            receipt,
        )
    return QueryAttempt.branch_result("found", conversation, receipt)


async def _list_files(client: Client, call: Call, input: ListFilesRequest) -> QueryAttempt[FilePage]:
    operation = "listFiles"
    if (
        input.purpose not in _FILE_PURPOSES
        or input.after
        and not is_safe_response_id(input.after)
        or type(input.limit) is not int
        or not 0 <= input.limit <= 100
    ):
        return _query_branch(
            operation, "defect", FilePage(), FailureKind.VALIDATION, "file page parameters are invalid"
        )
    query = {"limit": str(input.limit or 100)}
    if input.after:
        query["after"] = input.after
    if input.purpose:
        query["purpose"] = input.purpose
    exchange = await _exchange(client, call, "GET", "/files?" + urlencode(sorted(query.items())))
    if exchange.request_failure is not None:
        return QueryAttempt.branch_result("defect", FilePage(), Receipt(), exchange.request_failure)
    if exchange.read_failure or _transient_status(exchange.status):
        return QueryAttempt.retry(
            openai_failure(FailureKind.AVAILABILITY, operation, "file list is unavailable"),
            exchange.retry_after(),
        )
    receipt = exchange.receipt(call)
    if exchange.status != 200:
        return _query_branch(
            operation,
            "providerRejected",
            FilePage(),
            FailureKind.PROVIDER_REJECTION,
            "provider rejected file list",
            receipt,
        )
    page = _decode_file_page(exchange.body)
    if page is None:
        return _query_branch(
            operation,
            "invalidResponse",
            FilePage(),
            FailureKind.PROTOCOL,
            "provider returned invalid file page",
            receipt,
        )
    return QueryAttempt.branch_result("found", page, receipt)


async def _update_conversation(
    client: Client,
    call: Call,
    input: UpdateConversationRequest,
) -> MutationAttempt[Conversation]:
    operation = "updateConversation"
    identifier = input.conversation_id
    if not is_safe_response_id(identifier) or not _valid_metadata(input.metadata):
        return _mutation_branch(
            operation,
            "defect",
            Conversation(metadata={}),
            FailureKind.VALIDATION,
            "conversation ID or metadata is invalid",
        )
    return await _safe_write(
        client,
        call,
        operation,
        "POST",
        f"/conversations/{identifier}",
        identifier,
        "updated",
        Conversation(metadata={}),
        partial(_decode_conversation, identifier=identifier),
        {"metadata": input.metadata},
    )


async def _delete(
    client: Client,
    call: Call,
    operation: str,
    collection: str,
    identifier: str,
    wire_object: str = "",
) -> MutationAttempt[DeletedResponse]:
    if not is_safe_response_id(identifier):
        return _mutation_branch(
            operation, "defect", DeletedResponse(), FailureKind.VALIDATION, "OpenAI resource ID is invalid"
        )
    return await _safe_write(
        client,
        call,
        operation,
        "DELETE",
        f"/{collection}/{identifier}",
        identifier,
        "deleted",
        DeletedResponse(),
        partial(_decode_deletion, identifier=identifier, wire_object=wire_object),
    )


async def _safe_write(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    identifier: str,
    happy_branch: str,
    empty: Output,
    decode: Callable[[Any], Output | None],
    payload: Any = None,
) -> MutationAttempt[Output]:
    exchange = await _exchange(client, call, method, path, payload)
    if exchange.request_failure is not None:
        return MutationAttempt.branch_result("defect", empty, Receipt(), exchange.request_failure)
    if _transient_status(exchange.status):
        kind = (
            FailureKind.RATE_LIMIT
            if operation == "deleteResponse" and exchange.status == 429
            else FailureKind.AVAILABILITY
        )
        return _mutation_retry(
            operation, kind, "provider outcome could not be confirmed", exchange.retry_after()
        )
    if exchange.read_failure:
        kind = exchange.read_failure if operation == "deleteResponse" else FailureKind.AVAILABILITY
        delay = 0 if operation == "deleteResponse" else exchange.retry_after()
        return _mutation_retry(operation, kind, "provider outcome could not be confirmed", delay)
    receipt = exchange.receipt(call, identifier)
    if exchange.status != 200:
        if not _definite_refusal(exchange):
            return _mutation_retry(
                operation, FailureKind.TRANSPORT, "provider outcome is unknown", exchange.retry_after()
            )
        if exchange.status == 404:
            return _mutation_branch(
                operation, "notFound", empty, FailureKind.NOT_FOUND, "OpenAI resource was not found", receipt
            )
        return _mutation_branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            "provider rejected the write",
            receipt,
        )
    output = decode(exchange.body)
    if output is None:
        return _mutation_retry(operation, FailureKind.PROTOCOL, "provider returned an invalid write receipt")
    return MutationAttempt.branch_result(happy_branch, output, receipt)


async def _create_conversation(
    client: Client,
    call: Call,
    input: CreateConversationRequest,
) -> MutationAttempt[Conversation]:
    operation = "createConversation"
    empty = Conversation(metadata={})
    if not _valid_metadata(input.metadata) or not _valid_items(input.items):
        return _mutation_branch(
            operation,
            "defect",
            empty,
            FailureKind.VALIDATION,
            "conversation messages or metadata are invalid",
        )
    try:
        fence = Fence(
            call,
            CREATE_CONVERSATION_DEFINITION.step_defaults.execute_method_timeout,
            max_sends=call.max_sends,
        )
    except ValueError:
        return _mutation_branch(
            operation, "defect", empty, FailureKind.LOCAL_DEFECT, "dispatch fence could not be constructed"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _mutation_retry(operation, FailureKind.AVAILABILITY, "dispatch checkpoint is unreadable")
    prior_sends = decision.prior_send_upper_bound
    has_reached_cap = decision.kind == DecisionKind.READ_BACK_REQUIRED or prior_sends >= call.max_sends
    if decision.marker and decision.marker.provider_id:
        provider_id = decision.marker.provider_id
        read = await _exchange(client, call, "GET", f"/conversations/{quote(provider_id, safe='')}")
        conversation = _decode_conversation(read.body, provider_id) if read.status == 200 else None
        if conversation is not None:
            return MutationAttempt.branch_result("created", conversation, read.receipt(call, provider_id))
        if read.read_failure or read.status == 429 or read.status >= 500:
            return _mutation_retry(
                operation,
                FailureKind.AVAILABILITY,
                "conversation read-back is unavailable",
                read.retry_after(),
            )
        message = "created conversation could not be confirmed"
        if has_reached_cap:
            return MutationAttempt.uncertain(
                empty,
                openai_failure(FailureKind.TRANSPORT, operation, message),
                read.receipt(call, provider_id),
            )
        return _mutation_retry(operation, FailureKind.TRANSPORT, message)
    if has_reached_cap:
        return MutationAttempt.uncertain(
            empty,
            openai_failure(
                FailureKind.TRANSPORT,
                operation,
                "possible sends reached the configured cap without a conversation ID",
            ),
            Receipt(),
        )
    payload = {
        "items": [{"type": item.type, "role": item.role, "content": item.content} for item in input.items]
        if input.items
        else None,
        "metadata": input.metadata or None,
    }
    try:
        exchange = await fence.dispatch(
            lambda _deadline: _exchange(client, call, "POST", "/conversations", payload)
        )
        if exchange.request_failure is not None:
            if prior_sends:
                return _mutation_retry(
                    operation, FailureKind.AUTHENTICATION, "credentials are unavailable for resend"
                )
            await fence.record_not_sent()
            return MutationAttempt.branch_result("defect", empty, Receipt(), exchange.request_failure)
        if exchange.status in (429, 503):
            await fence.record_can_resend()
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "provider requested a retry", exchange.retry_after()
            )
        final_send = prior_sends + 1 >= call.max_sends
        if exchange.read_failure or (exchange.status != 200 and not _definite_refusal(exchange)):
            if final_send:
                return MutationAttempt.uncertain(
                    empty,
                    openai_failure(
                        FailureKind.TRANSPORT, operation, "possible sends reached the configured cap"
                    ),
                    Receipt(),
                )
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "provider outcome is unknown")
        receipt = exchange.receipt(call)
        if exchange.status != 200:
            if prior_sends:
                message = "an earlier send may have created a conversation"
                if final_send:
                    return MutationAttempt.uncertain(
                        empty, openai_failure(FailureKind.TRANSPORT, operation, message), receipt
                    )
                return _mutation_retry(operation, FailureKind.TRANSPORT, message)
            await fence.record_can_resend()
            return _mutation_branch(
                operation,
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                "provider rejected conversation creation",
                receipt,
            )
        conversation = _decode_conversation(exchange.body)
        if conversation is None:
            message = "provider returned invalid conversation data"
            if final_send:
                return MutationAttempt.uncertain(
                    empty, openai_failure(FailureKind.PROTOCOL, operation, message), receipt
                )
            return _mutation_retry(operation, FailureKind.PROTOCOL, message)
        try:
            await fence.record_provider_id(conversation.id)
        except CheckpointError:
            # The provider already confirmed creation.
            pass
        return MutationAttempt.branch_result("created", conversation, exchange.receipt(call, conversation.id))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, WriteWindowTimeoutError):
        return _mutation_retry(operation, FailureKind.AVAILABILITY, "dispatch checkpoint could not be saved")


def _query_branch(
    operation: str,
    branch: str,
    empty: Output,
    kind: FailureKind,
    message: str,
    receipt: Receipt | None = None,
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, empty, receipt or Receipt(), openai_failure(kind, operation, message)
    )


def _mutation_branch(
    operation: str,
    branch: str,
    empty: Output,
    kind: FailureKind,
    message: str,
    receipt: Receipt | None = None,
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, empty, receipt or Receipt(), openai_failure(kind, operation, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(openai_failure(kind, operation, message), delay)


def _transient_status(status: int) -> bool:
    return status in (408, 429) or status >= 500


def _definite_refusal(exchange: _Exchange) -> bool:
    body = exchange.body
    if (
        exchange.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422)
        or not isinstance(body, dict)
        or "id" in body
    ):
        return False
    error = body.get("error")
    return (
        isinstance(error, dict) and isinstance(error.get("message"), str) and bool(error["message"].strip())
    )


def _has_write_error(body: Any) -> bool:
    return isinstance(body, dict) and body.get("error") is not None


def _valid_metadata(metadata: dict[str, str] | None) -> bool:
    return metadata is None or (
        isinstance(metadata, dict)
        and len(metadata) <= 16
        and all(
            _has_utf8_length(key, 1, 64) and _has_utf8_length(value, 0, 512)
            for key, value in metadata.items()
        )
    )


def _valid_items(items: tuple[ConversationMessage, ...]) -> bool:
    if len(items) > 20:
        return False
    return all(
        item.type == "message"
        and item.role in ("user", "assistant", "system", "developer")
        and _has_utf8_length(item.content, 1, 65_536)
        and bool(item.content.strip())
        for item in items
    )


def _has_utf8_length(text: str, minimum: int, maximum: int) -> bool:
    try:
        return isinstance(text, str) and minimum <= len(text.encode()) <= maximum
    except UnicodeEncodeError:
        return False


def _decode_conversation(body: Any, identifier: str = "") -> Conversation | None:
    if not isinstance(body, dict) or body.get("object") != "conversation":
        return None
    response_id, created_at, metadata = body.get("id"), body.get("created_at"), body.get("metadata")
    if (
        not isinstance(response_id, str)
        or not is_safe_response_id(response_id)
        or identifier
        and response_id != identifier
        or type(created_at) is not int
        or not 0 < created_at < (1 << 63)
        or metadata is not None
        and (
            not isinstance(metadata, dict)
            or not all(isinstance(value, str) or value is None for value in metadata.values())
        )
    ):
        return None
    if metadata is not None:
        metadata = {key: value or "" for key, value in metadata.items()}
    return Conversation(response_id, created_at, metadata or {})


def _decode_deletion(body: Any, identifier: str, wire_object: str) -> DeletedResponse | None:
    if not isinstance(body, dict) or body.get("id") != identifier or body.get("deleted") is not True:
        return None
    if wire_object and body.get("object") != wire_object:
        return None
    return DeletedResponse(identifier, True)


def _decode_file_page(body: Any) -> FilePage | None:
    if not isinstance(body, dict) or body.get("object") != "list" or not isinstance(body.get("data"), list):
        return None
    has_more, last_id = body.get("has_more"), body.get("last_id")
    if has_more is None:
        has_more = False
    if last_id is None:
        last_id = ""
    if (
        not isinstance(has_more, bool)
        or not isinstance(last_id, str)
        or has_more
        and not is_safe_response_id(last_id)
    ):
        return None
    files = []
    for value in body["data"]:
        file = _decode_file(value)
        if file is None:
            return None
        files.append(file)
    return FilePage(tuple(files), has_more, last_id)


def _decode_file(body: Any) -> File | None:
    if not isinstance(body, dict) or body.get("object") != "file":
        return None
    identifier, filename, purpose = body.get("id"), body.get("filename"), body.get("purpose")
    created_at, size = body.get("created_at"), body.get("bytes")
    if (
        not isinstance(identifier, str)
        or not is_safe_response_id(identifier)
        or not isinstance(filename, str)
        or not filename
        or type(created_at) is not int
        or not 0 < created_at < (1 << 63)
        or purpose is not None
        and not isinstance(purpose, str)
        or size is not None
        and (type(size) is not int or not 0 <= size < (1 << 63))
    ):
        return None
    return File(identifier, filename, purpose or "", size, created_at)
