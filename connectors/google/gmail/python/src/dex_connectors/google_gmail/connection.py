# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# connectorctl: handwritten facade
"""Typed Gmail operation set bound to one logical Dex connection."""

from typing import TypeVar

from dex_connectors.sdk import ConnectionRef, Mutation, Query

from .definitions import (
    GET_LABEL_DEFINITION,
    GET_MESSAGE_DEFINITION,
    GET_THREAD_DEFINITION,
    LIST_LABELS_DEFINITION,
    LIST_MESSAGES_DEFINITION,
    LIST_THREADS_DEFINITION,
    PROVIDER,
    REPLY_TO_MESSAGE_DEFINITION,
    SEND_MESSAGE_DEFINITION,
)
from .mailbox import (
    GetLabelOperation,
    GetThreadOperation,
    ListLabelsOperation,
    ListMessagesOperation,
    ListThreadsOperation,
)
from .models import (
    GetLabelInput,
    GetMessageInput,
    GetThreadInput,
    Label,
    LabelsList,
    ListLabelsInput,
    ListMessagesInput,
    ListThreadsInput,
    Message,
    MessagesPage,
    ReplyToMessageInput,
    SendMessageInput,
    SendMessageOutput,
    Thread,
    ThreadsPage,
)
from .operations import GetMessageOperation, ReplyToMessageOperation, SendMessageOperation
from .provider import GmailProvider


class Connection:
    """Nonserializable binding of Gmail operations to one static connection.

    Step factories and agent tools read each operation through its method, such
    as ``connection.send_message()``. The caller closes a provider-backed
    connection with ``aclose`` after its Steps stop; a mock connection owns no
    transport, so closing it has no effect.
    """

    __slots__ = (
        "_get_message",
        "_send_message",
        "_reply_to_message",
        "_client",
        "reference",
        "_list_messages",
        "_list_threads",
        "_get_thread",
        "_list_labels",
        "_get_label",
    )

    def __init__(
        self,
        reference: ConnectionRef,
        get_message: Query[GetMessageInput, Message],
        send_message: Mutation[SendMessageInput, SendMessageOutput],
        reply_to_message: Mutation[ReplyToMessageInput, SendMessageOutput],
        client: GmailProvider | None = None,
        *,
        list_messages: Query[ListMessagesInput, MessagesPage] | None = None,
        list_threads: Query[ListThreadsInput, ThreadsPage] | None = None,
        get_thread: Query[GetThreadInput, Thread] | None = None,
        list_labels: Query[ListLabelsInput, LabelsList] | None = None,
        get_label: Query[GetLabelInput, Label] | None = None,
    ) -> None:
        """Require the shared Google provider, a static name, and Gmail operation identities.

        Raises:
            ValueError: If the reference is invalid or not a ``google`` provider
                reference, an operation is missing, or an operation belongs to
                another Connector operation.
        """
        if reference is None:
            raise ValueError("Gmail connection reference is required")
        reference.validate()
        if reference.provider != PROVIDER:
            raise ValueError("Gmail connection provider must be google")
        if get_message is None or send_message is None or reply_to_message is None:
            raise ValueError("all Gmail operations are required")
        for operation, definition in (
            (get_message, GET_MESSAGE_DEFINITION),
            (list_messages, LIST_MESSAGES_DEFINITION),
            (list_threads, LIST_THREADS_DEFINITION),
            (get_thread, GET_THREAD_DEFINITION),
            (list_labels, LIST_LABELS_DEFINITION),
            (get_label, GET_LABEL_DEFINITION),
            (send_message, SEND_MESSAGE_DEFINITION),
            (reply_to_message, REPLY_TO_MESSAGE_DEFINITION),
        ):
            if operation is not None and operation.definition().operation != definition.operation:
                raise ValueError("Gmail connection operation identity differs")
        # Stable provider and name used by Dex Web Connections.
        self.reference = reference
        self._get_message = get_message
        self._send_message = send_message
        self._reply_to_message = reply_to_message
        self._client = client
        self._list_messages = list_messages
        self._list_threads = list_threads
        self._get_thread = get_thread
        self._list_labels = list_labels
        self._get_label = get_label

    def get_message(self) -> Query[GetMessageInput, Message]:
        """Return the full-message read Query used by an application Step or agent tool."""
        return self._get_message

    def send_message(self) -> Mutation[SendMessageInput, SendMessageOutput]:
        """Return the new-message send Mutation used by an application Step or agent tool."""
        return self._send_message

    def reply_to_message(self) -> Mutation[ReplyToMessageInput, SendMessageOutput]:
        """Return the source-thread reply Mutation used by an application Step or agent tool."""
        return self._reply_to_message

    def list_messages(self) -> Query[ListMessagesInput, MessagesPage]:
        """Return the bound ListMessages Query."""
        return _require_query(self._list_messages)

    def list_threads(self) -> Query[ListThreadsInput, ThreadsPage]:
        """Return the bound ListThreads Query."""
        return _require_query(self._list_threads)

    def get_thread(self) -> Query[GetThreadInput, Thread]:
        """Return the bound GetThread Query."""
        return _require_query(self._get_thread)

    def list_labels(self) -> Query[ListLabelsInput, LabelsList]:
        """Return the bound ListLabels Query."""
        return _require_query(self._list_labels)

    def get_label(self) -> Query[GetLabelInput, Label]:
        """Return the bound GetLabel Query."""
        return _require_query(self._get_label)

    async def aclose(self) -> None:
        """Close the provider's owned HTTP client, if this connection has one."""
        if self._client is not None:
            await self._client.close()

    def __repr__(self) -> str:
        """Keep provider transport and credentials out of logs."""
        return "gmail.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        """Prevent a live connection from entering durable Flow state."""
        raise TypeError("Gmail connections cannot be serialized")


def new_connection(client: GmailProvider, reference: ConnectionRef) -> Connection:
    """Bind one provider client and explicit Dex ConnectionRef to all operations.

    Raises:
        ValueError: If the client or reference is missing or invalid.
    """
    if client is None or reference is None:
        raise ValueError("Gmail client and connection reference are required")
    return Connection(
        reference,
        GetMessageOperation(client),
        SendMessageOperation(client),
        ReplyToMessageOperation(client),
        client,
        list_messages=ListMessagesOperation(client),
        list_threads=ListThreadsOperation(client),
        get_thread=GetThreadOperation(client),
        list_labels=ListLabelsOperation(client),
        get_label=GetLabelOperation(client),
    )


def new_connection_with_operations(
    get_message: Query[GetMessageInput, Message],
    send_message: Mutation[SendMessageInput, SendMessageOutput],
    reply_to_message: Mutation[ReplyToMessageInput, SendMessageOutput],
    reference: ConnectionRef,
    *,
    list_messages: Query[ListMessagesInput, MessagesPage] | None = None,
    list_threads: Query[ListThreadsInput, ThreadsPage] | None = None,
    get_thread: Query[GetThreadInput, Thread] | None = None,
    list_labels: Query[ListLabelsInput, LabelsList] | None = None,
    get_label: Query[GetLabelInput, Label] | None = None,
) -> Connection:
    """Bind mock or custom operations to the same connection identity as the real provider.

    Raises:
        ValueError: If an operation is missing or belongs to another operation,
            or the reference is not a valid ``google`` provider reference.
    """
    return Connection(
        reference,
        get_message,
        send_message,
        reply_to_message,
        list_messages=list_messages,
        list_threads=list_threads,
        get_thread=get_thread,
        list_labels=list_labels,
        get_label=get_label,
    )


_QueryInput = TypeVar("_QueryInput")
_QueryOutput = TypeVar("_QueryOutput")


def _require_query(query: Query[_QueryInput, _QueryOutput] | None) -> Query[_QueryInput, _QueryOutput]:
    if query is None:
        raise ValueError("Gmail custom connection did not bind this mailbox operation")
    return query


__all__ = ["Connection", "new_connection", "new_connection_with_operations"]
