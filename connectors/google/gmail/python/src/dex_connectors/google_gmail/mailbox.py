# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Gmail message, thread, and label queries."""

import json
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TypeVar
from urllib.parse import quote

from dex_connectors.sdk import Call, FailureKind, QueryAttempt, QueryDefinition, Receipt

from .definitions import (
    GET_LABEL_DEFINITION,
    GET_THREAD_DEFINITION,
    LIST_LABELS_DEFINITION,
    LIST_MESSAGES_DEFINITION,
    LIST_THREADS_DEFINITION,
)
from .models import (
    GetLabelInput,
    GetThreadInput,
    Label,
    LabelsList,
    ListLabelsInput,
    ListMessagesInput,
    ListThreadsInput,
    MessageIdentity,
    MessagesPage,
    Thread,
    ThreadIdentity,
    ThreadsPage,
)
from .operations import _failure, _retry_after, _status_failure_kind
from .provider import (
    GmailProvider,
    GmailResponseReadFailure,
    GmailResponseTooLarge,
    ProviderTransportError,
    decode_message,
)


class ListMessagesOperation:
    """Search a page of Gmail message identities."""

    def __init__(self, provider: GmailProvider) -> None:
        self._provider = provider

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return LIST_MESSAGES_DEFINITION

    async def invoke(self, call: Call, input: ListMessagesInput) -> QueryAttempt[MessagesPage]:
        """Return message and thread IDs plus pagination."""
        params = _list_params(input)
        if params is None:
            return _branch(
                "defect", MessagesPage(), FailureKind.VALIDATION, "Gmail message search input is invalid"
            )
        return await _read(
            self._provider, call, "listMessages", "/users/me/messages", MessagesPage(), _messages_page, params
        )


class ListThreadsOperation:
    """Search a page of Gmail conversation identities."""

    def __init__(self, provider: GmailProvider) -> None:
        self._provider = provider

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return LIST_THREADS_DEFINITION

    async def invoke(self, call: Call, input: ListThreadsInput) -> QueryAttempt[ThreadsPage]:
        """Return thread IDs and snippets plus pagination."""
        params = _list_params(input)
        if params is None:
            return _branch(
                "defect", ThreadsPage(), FailureKind.VALIDATION, "Gmail thread search input is invalid"
            )
        return await _read(
            self._provider, call, "listThreads", "/users/me/threads", ThreadsPage(), _threads_page, params
        )


class GetThreadOperation:
    """Read a single Gmail conversation and decode its messages."""

    def __init__(self, provider: GmailProvider) -> None:
        self._provider = provider

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return GET_THREAD_DEFINITION

    async def invoke(self, call: Call, input: GetThreadInput) -> QueryAttempt[Thread]:
        """Return a conversation in Gmail's original message order."""
        if not _valid_id(input.thread_id):
            return _branch("defect", Thread(), FailureKind.VALIDATION, "Gmail thread ID is invalid")
        path = "/users/me/threads/" + _path_id(input.thread_id)
        return await _read(
            self._provider, call, "getThread", path, Thread(), _thread, {"format": "full"}, input.thread_id
        )


class ListLabelsOperation:
    """List visible Gmail system and user labels."""

    def __init__(self, provider: GmailProvider) -> None:
        self._provider = provider

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return LIST_LABELS_DEFINITION

    async def invoke(self, call: Call, input: ListLabelsInput) -> QueryAttempt[LabelsList]:
        """Return label metadata without message bodies."""
        return await _read(self._provider, call, "listLabels", "/users/me/labels", LabelsList(), _labels)


class GetLabelOperation:
    """Read a single Gmail label and its counts."""

    def __init__(self, provider: GmailProvider) -> None:
        self._provider = provider

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return GET_LABEL_DEFINITION

    async def invoke(self, call: Call, input: GetLabelInput) -> QueryAttempt[Label]:
        """Return one label with totals and unread counts."""
        if not _valid_id(input.label_id):
            return _branch("defect", Label(), FailureKind.VALIDATION, "Gmail label ID is invalid")
        return await _read(
            self._provider,
            call,
            "getLabel",
            "/users/me/labels/" + _path_id(input.label_id),
            Label(),
            _label,
            object_id=input.label_id,
        )


Output = TypeVar("Output")


async def _read(
    provider: GmailProvider,
    call: Call,
    operation: str,
    path: str,
    empty: Output,
    decode: Callable[[dict[str, object]], Output],
    query: dict[str, str | list[str]] | None = None,
    object_id: str = "",
) -> QueryAttempt[Output]:
    try:
        credential = await provider.resolve_credentials(call)
    except Exception:
        return _branch("defect", empty, FailureKind.AUTHENTICATION, "Gmail credentials are unavailable")
    try:
        reply, _ = await provider.request(
            call, credential, "GET", path, query=query, error_body_limit=64 << 10
        )
        status, headers, body = reply.status_code, reply.headers, reply.body
    except GmailResponseTooLarge as error:
        status, headers, body = error.status_code, error.headers, b""
        if 200 <= status < 300:
            return _branch(
                "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE, "Gmail response exceeded the limit"
            )
    except (ProviderTransportError, GmailResponseReadFailure):
        return QueryAttempt.retry(_failure("mailboxRead", FailureKind.TRANSPORT, "Gmail read failed"))
    if status in (408, 429) or status >= 500:
        try:
            delay = _retry_after(headers)
        except ValueError:
            delay = 0
        kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
        return QueryAttempt.retry(_failure(operation, kind, "Gmail read is temporarily unavailable"), delay)
    if object_id and status == 404:
        return _branch("notFound", empty, FailureKind.NOT_FOUND, "Gmail resource was not found")
    if status != 200:
        return _branch(
            "providerRejected", empty, _status_failure_kind(status), f"Gmail rejected HTTP {status}"
        )
    try:
        document = _object(json.loads(body))
        if object_id and document.get("id") != object_id:
            raise ValueError("Gmail resource identity changed")
        result = decode(document)
    except (ValueError, TypeError, KeyError, OverflowError):
        return _branch("invalidResponse", empty, FailureKind.PROTOCOL, "Gmail returned invalid mailbox JSON")
    if object_id:
        receipt = Receipt(provider="gmail", provider_object_id=object_id, observed_at=datetime.now(UTC))
        return QueryAttempt.branch_result("found", result, receipt)
    return QueryAttempt.branch_result("listed", result, Receipt())


def _branch(branch: str, empty: Output, kind: FailureKind, message: str) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure("mailboxRead", kind, message))


def _list_params(input: ListMessagesInput | ListThreadsInput) -> dict[str, str | list[str]] | None:
    if (
        not _valid_token(input.query)
        or not _valid_token(input.page_token)
        or type(input.max_results) is not int
        or not 0 <= input.max_results <= 500
        or any(not _valid_id(label) for label in (input.label_ids or ()))
    ):
        return None
    params: dict[str, str | list[str]] = {}
    if input.include_spam_trash:
        params["includeSpamTrash"] = "true"
    if input.label_ids:
        params["labelIds"] = list(input.label_ids)
    if input.max_results:
        params["maxResults"] = str(input.max_results)
    if input.page_token:
        params["pageToken"] = input.page_token
    if input.query:
        params["q"] = input.query
    return params


def _valid_token(value: str, limit: int = 4096) -> bool:
    try:
        return len(value.encode()) <= limit and "\r" not in value and "\n" not in value
    except UnicodeEncodeError:
        return False


def _valid_id(value: str) -> bool:
    return bool(value) and value not in (".", "..") and "/" not in value and _valid_token(value, 256)


def _path_id(value: str) -> str:
    return quote(value, safe="$&+:=@")


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("expected JSON object")
    return value


def _array(document: dict[str, object], key: str) -> list[object]:
    values = document.get(key)
    if values is None:
        return []
    if not isinstance(values, list):
        raise ValueError("expected array")
    return values


def _text(document: dict[str, object], key: str) -> str:
    value = document.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected string")
    return value


def _integer(document: dict[str, object], key: str) -> int:
    value = document.get(key)
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("expected integer")
    return value


def _identity(document: dict[str, object], key: str) -> str:
    value = _text(document, key)
    if not _valid_id(value):
        raise ValueError("invalid Gmail identity")
    return value


def _page_info(document: dict[str, object]) -> tuple[str, int]:
    token = _text(document, "nextPageToken")
    estimate = _integer(document, "resultSizeEstimate")
    if not _valid_token(token) or estimate < 0:
        raise ValueError("invalid Gmail pagination")
    return token, estimate


def _messages_page(document: dict[str, object]) -> MessagesPage:
    token, estimate = _page_info(document)
    messages = tuple(
        MessageIdentity(_identity(item, "id"), _identity(item, "threadId"))
        for item in map(_object, _array(document, "messages"))
    )
    return MessagesPage(messages, token, estimate)


def _threads_page(document: dict[str, object]) -> ThreadsPage:
    token, estimate = _page_info(document)
    threads = tuple(
        ThreadIdentity(_identity(item, "id"), _text(item, "snippet"))
        for item in map(_object, _array(document, "threads"))
    )
    return ThreadsPage(threads, token, estimate)


def _thread(document: dict[str, object]) -> Thread:
    thread_id = _identity(document, "id")
    messages = tuple(decode_message(_object(item)) for item in _array(document, "messages"))
    if not messages or any(message.thread_id != thread_id for message in messages):
        raise ValueError("invalid Gmail thread messages")
    return Thread(thread_id, _text(document, "snippet"), messages)


def _label(document: dict[str, object]) -> Label:
    name = _text(document, "name")
    if not name:
        raise ValueError("Gmail label name is missing")
    return Label(
        _identity(document, "id"),
        name,
        _text(document, "type"),
        _integer(document, "messagesTotal"),
        _integer(document, "messagesUnread"),
        _integer(document, "threadsTotal"),
        _integer(document, "threadsUnread"),
    )


def _labels(document: dict[str, object]) -> LabelsList:
    return LabelsList(tuple(_label(_object(item)) for item in _array(document, "labels")))
