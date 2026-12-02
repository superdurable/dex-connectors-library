# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Front directory, contact, message, and comment operations."""

import re
from collections.abc import Callable
from datetime import datetime
from functools import partial
from typing import Any, TypeVar
from urllib.parse import quote

from dex_connectors.sdk import (
    Call,
    CallID,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    GET_CONTACT_DEFINITION,
    GET_MESSAGE_DEFINITION,
    LIST_CONTACTS_DEFINITION,
    LIST_CONVERSATION_COMMENTS_DEFINITION,
    LIST_CONVERSATION_MESSAGES_DEFINITION,
    LIST_INBOXES_DEFINITION,
    LIST_TAGS_DEFINITION,
    LIST_TEAMMATES_DEFINITION,
    SEND_NEW_MESSAGE_DEFINITION,
)
from .client import (
    Client,
    Exchange,
    _recipient,
    _teammate,
    decode_json,
    decode_page,
    failure,
    receipt,
    resource_id,
    timestamp,
    truncate_utf8,
)
from .models import (
    Comment,
    CommentsPage,
    Contact,
    ContactHandle,
    ContactsPage,
    DirectoryPage,
    DirectoryRecord,
    GetContactInput,
    GetMessageInput,
    ListContactsInput,
    ListConversationCommentsInput,
    ListConversationMessagesInput,
    ListInboxesInput,
    ListTagsInput,
    ListTeammatesInput,
    Message,
    MessagesPage,
    SendNewMessageInput,
    SentMessage,
)
from .operations import _is_terminal_credential_error, build_reply_html


class GetContactOperation:
    """Read one Front contact by its contact ID."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return GET_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: GetContactInput) -> QueryAttempt[Contact]:
        """Read one Front contact by its contact ID."""
        return await _get_contact(self._client, call, input)


class ListContactsOperation:
    """List one bounded page of Front contacts."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_CONTACTS_DEFINITION

    async def invoke(self, call: Call, input: ListContactsInput) -> QueryAttempt[ContactsPage]:
        """List one bounded page of Front contacts."""
        return await _list_contacts(self._client, call, input)


class ListInboxesOperation:
    """List the Front inboxes visible to the connection."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_INBOXES_DEFINITION

    async def invoke(self, call: Call, input: ListInboxesInput) -> QueryAttempt[DirectoryPage]:
        """List the Front inboxes visible to the connection."""
        return await _directory(self._client, call, "listInboxes", "/inboxes", "inbox", None)


class ListTagsOperation:
    """List one bounded page of Front tags."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_TAGS_DEFINITION

    async def invoke(self, call: Call, input: ListTagsInput) -> QueryAttempt[DirectoryPage]:
        """List one bounded page of Front tags."""
        return await _list_tags(self._client, call, input)


class ListTeammatesOperation:
    """List the Front teammates visible to the connection."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_TEAMMATES_DEFINITION

    async def invoke(self, call: Call, input: ListTeammatesInput) -> QueryAttempt[DirectoryPage]:
        """List the Front teammates visible to the connection."""
        return await _directory(self._client, call, "listTeammates", "/teammates", "teammate", None)


class GetMessageOperation:
    """Read one Front message by its message ID."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return GET_MESSAGE_DEFINITION

    async def invoke(self, call: Call, input: GetMessageInput) -> QueryAttempt[Message]:
        """Read one Front message by its message ID."""
        return await _get_message(self._client, call, input)


class ListConversationMessagesOperation:
    """List one bounded page of messages in a Front conversation."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_CONVERSATION_MESSAGES_DEFINITION

    async def invoke(self, call: Call, input: ListConversationMessagesInput) -> QueryAttempt[MessagesPage]:
        """List one bounded page of messages in a Front conversation."""
        return await _list_conversation_messages(self._client, call, input)


class ListConversationCommentsOperation:
    """List internal comments in a Front conversation."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_CONVERSATION_COMMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListConversationCommentsInput) -> QueryAttempt[CommentsPage]:
        """List internal comments in a Front conversation."""
        return await _list_conversation_comments(self._client, call, input)


class SendNewMessageOperation:
    """Send a message that starts a Front conversation."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return SEND_NEW_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SendNewMessageInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: SendNewMessageInput) -> MutationAttempt[SentMessage]:
        """Send a message that starts a Front conversation."""
        return await _send_new_message(self._client, call, input)


Output = TypeVar("Output")
_PAGE_TOKEN = re.compile(r"[A-Za-z0-9._~-]{1,1000}\Z")
_MESSAGE_UID = re.compile(r"[A-Za-z0-9]{1,64}\Z")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})
_SEND_OPERATION = "sendNewMessage"
_MAX_BODY_BYTES = 16_384
_MAX_REPLY_TEXT_BYTES = 65_536


async def _get_contact(client: Client, call: Call, input: GetContactInput) -> QueryAttempt[Contact]:
    operation = "getContact"
    if not _valid_id(input.contact_id, "contact"):
        return _query_defect(operation, Contact(), "contactId must be a Front crd_ ID")
    return await _read_one(client, call, operation, "/contacts/", input.contact_id, Contact(), _contact)


async def _get_message(client: Client, call: Call, input: GetMessageInput) -> QueryAttempt[Message]:
    operation = "getMessage"
    if not _valid_id(input.message_id, "message"):
        return _query_defect(operation, Message(), "messageId must be a Front msg_ ID")
    return await _read_one(client, call, operation, "/messages/", input.message_id, Message(), _message)


async def _list_contacts(client: Client, call: Call, input: ListContactsInput) -> QueryAttempt[ContactsPage]:
    operation = "listContacts"
    parameters = _page_parameters(input.page_size, input.page_token)
    if parameters is None:
        return _query_defect(operation, ContactsPage(), "pageSize or pageToken is invalid")
    return await _read_list(
        client,
        call,
        operation,
        "/contacts",
        ContactsPage(),
        _contact,
        ContactsPage,
        parameters=parameters,
    )


async def _list_tags(client: Client, call: Call, input: ListTagsInput) -> QueryAttempt[DirectoryPage]:
    operation = "listTags"
    parameters = _page_parameters(input.page_size, input.page_token)
    if parameters is None:
        return _query_defect(operation, DirectoryPage(), "pageSize or pageToken is invalid")
    return await _directory(client, call, operation, "/tags", "tag", parameters)


async def _list_conversation_messages(
    client: Client,
    call: Call,
    input: ListConversationMessagesInput,
) -> QueryAttempt[MessagesPage]:
    operation = "listConversationMessages"
    parameters = _page_parameters(input.page_size, input.page_token)
    if parameters is None or not _valid_id(input.conversation_id, "conversation"):
        return _query_defect(operation, MessagesPage(), "conversationId, pageSize, or pageToken is invalid")
    return await _read_list(
        client,
        call,
        operation,
        f"/conversations/{input.conversation_id}/messages",
        MessagesPage(),
        _message,
        MessagesPage,
        parameters=parameters,
        object_id=input.conversation_id,
    )


async def _list_conversation_comments(
    client: Client,
    call: Call,
    input: ListConversationCommentsInput,
) -> QueryAttempt[CommentsPage]:
    operation = "listConversationComments"
    if not _valid_id(input.conversation_id, "conversation"):
        return _query_defect(operation, CommentsPage(), "conversationId must be a Front cnv_ ID")
    return await _read_list(
        client,
        call,
        operation,
        f"/conversations/{input.conversation_id}/comments",
        CommentsPage(),
        _comment,
        lambda comments, _: CommentsPage(comments),
        object_id=input.conversation_id,
        uses_token=False,
    )


async def _directory(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    kind: str,
    parameters: dict[str, str] | None,
) -> QueryAttempt[DirectoryPage]:
    return await _read_list(
        client,
        call,
        operation,
        path,
        DirectoryPage(),
        partial(_directory_record, kind=kind),
        DirectoryPage,
        parameters=parameters,
    )


Resource = TypeVar("Resource", Contact, Message)
Record = TypeVar("Record")


async def _read_one(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    object_id: str,
    empty: Resource,
    decode: Callable[[dict[str, Any]], Resource],
) -> QueryAttempt[Resource]:
    credentials, credential_failure, _ = await client.resolve_credentials(call, operation)
    if credential_failure:
        return QueryAttempt.branch_result("defect", empty, Receipt(), credential_failure)
    assert credentials is not None
    result = await client.exchange(credentials, operation, "GET", path + object_id)
    observed = receipt(call, object_id)
    if result.outcome != "succeeded":
        return _query_exchange_failure(result, empty, observed, allows_not_found=True)
    try:
        output = decode(decode_json(result.body))
        if output.id != object_id:
            raise ValueError("mismatched Front identity")
    except (ValueError, TypeError, KeyError, AttributeError):
        return _query_invalid(operation, empty, observed, "Front returned an invalid resource identity")
    return QueryAttempt.branch_result("found", output, observed)


async def _read_list(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    empty: Output,
    decode: Callable[[dict[str, Any]], Record],
    make_page: Callable[[tuple[Record, ...], str], Output],
    *,
    parameters: dict[str, str] | None = None,
    object_id: str = "",
    uses_token: bool = True,
) -> QueryAttempt[Output]:
    credentials, credential_failure, _ = await client.resolve_credentials(call, operation)
    if credential_failure:
        return QueryAttempt.branch_result("defect", empty, Receipt(), credential_failure)
    assert credentials is not None
    result = await client.exchange(credentials, operation, "GET", path, parameters=parameters)
    observed = receipt(call, object_id)
    if result.outcome != "succeeded":
        return _query_exchange_failure(result, empty, observed, allows_not_found=bool(object_id))
    try:
        page = decode_page(result.body, "Front returned an invalid resource list")
        entries = tuple(decode(item) for item in page["_results"])
        token = (
            client.next_page_token((page.get("_pagination") or {}).get("next"), path) if uses_token else ""
        )
    except (ValueError, TypeError, KeyError, AttributeError):
        return _query_invalid(operation, empty, observed, "Front returned an invalid resource list")
    return QueryAttempt.branch_result("listed", make_page(entries, token), observed)


def _page_parameters(size: int, token: str) -> dict[str, str] | None:
    if type(size) is not int or not 0 <= size <= 100 or token and not _PAGE_TOKEN.fullmatch(token):
        return None
    parameters = {"limit": str(size or 25)}
    if token:
        parameters["page_token"] = token
    return parameters


def _query_exchange_failure(
    result: Exchange,
    empty: Output,
    observed: Receipt,
    *,
    allows_not_found: bool,
) -> QueryAttempt[Output]:
    assert result.error is not None
    if result.retryable:
        return QueryAttempt.retry(result.error, result.retry_after)
    branch = {"defect": "defect", "invalid": "invalidResponse"}.get(result.outcome, "providerRejected")
    if allows_not_found and result.outcome == "notFound":
        branch = "notFound"
    return QueryAttempt.branch_result(
        branch, empty, Receipt() if branch == "defect" else observed, result.error
    )


def _query_defect(operation: str, empty: Output, message: str) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        "defect", empty, Receipt(), failure(FailureKind.VALIDATION, operation, message)
    )


def _query_invalid(operation: str, empty: Output, observed: Receipt, message: str) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        "invalidResponse", empty, observed, failure(FailureKind.PROTOCOL, operation, message)
    )


def _contact(wire: dict[str, Any]) -> Contact:
    resource_id(_text(wire, "id"), "contact", "contact", "crd_1y8sp71")
    handles = tuple(
        ContactHandle(_text(item, "handle"), _text(item, "source")) for item in _children(wire, "handles")
    )
    lists = tuple(name for item in _children(wire, "lists") if (name := _text(item, "name")))
    return Contact(
        _text(wire, "id"),
        _text(wire, "name"),
        _text(wire, "description"),
        handles,
        lists,
        _boolean(wire, "is_private"),
        timestamp(wire.get("updated_at")),
    )


def _message(wire: dict[str, Any]) -> Message:
    identifier = _text(wire, "id")
    resource_id(identifier, "message", "message", "msg_1q15qmtq")
    body, truncated = truncate_utf8(_text(wire, "body"), _MAX_BODY_BYTES)
    return Message(
        id=identifier,
        type=_text(wire, "type"),
        is_inbound=_boolean(wire, "is_inbound"),
        is_draft=bool(_text(wire, "draft_mode")),
        subject=_text(wire, "subject"),
        blurb=_text(wire, "blurb"),
        body=body,
        is_body_truncated=truncated,
        author=_teammate(wire.get("author")),
        recipients=tuple(_recipient(item) for item in _children(wire, "recipients")),
        created_at=timestamp(wire.get("created_at")) or Message().created_at,
    )


def _comment(wire: dict[str, Any]) -> Comment:
    identifier = _text(wire, "id")
    resource_id(identifier, "comment", "comment", "com_1ywg3f2")
    body, truncated = truncate_utf8(_text(wire, "body"), _MAX_BODY_BYTES)
    return Comment(
        id=identifier,
        body=body,
        is_body_truncated=truncated,
        author=_teammate(wire.get("author")),
        is_pinned=_boolean(wire, "is_pinned"),
        posted_at=timestamp(wire.get("posted_at")) or Comment().posted_at,
    )


def _directory_record(wire: dict[str, Any], kind: str) -> DirectoryRecord:
    identifier = _text(wire, "id")
    resource_id(identifier, kind, kind, kind)
    name = _text(wire, "name")
    first_name, last_name = _text(wire, "first_name"), _text(wire, "last_name")
    if kind == "teammate":
        name = f"{first_name} {last_name}".strip()
    if not name:
        raise ValueError("Front resource name is empty")
    return DirectoryRecord(identifier, name)


def _valid_id(value: str, kind: str) -> bool:
    try:
        resource_id(value, kind, kind, kind)
    except (ValueError, TypeError):
        return False
    return True


def _text(wire: dict[str, Any], field: str) -> str:
    value = wire.get(field)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Front field is not text")
    return value


def _boolean(wire: dict[str, Any], field: str) -> bool:
    value = wire.get(field)
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError("Front field is not boolean")
    return value


def _children(wire: dict[str, Any], field: str) -> list[dict[str, Any]]:
    value = wire.get(field)
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise ValueError("Front field is not an object list")
    return value


async def _send_new_message(
    client: Client, call: Call, input: SendNewMessageInput
) -> MutationAttempt[SentMessage]:
    empty = SentMessage()
    if not _valid_send(input):
        return MutationAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            failure(
                FailureKind.VALIDATION, _SEND_OPERATION, "channel, recipient, text, or author is invalid"
            ),
        )
    try:
        fence = Fence(
            call, SEND_NEW_MESSAGE_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
        )
    except ValueError:
        return MutationAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            failure(FailureKind.LOCAL_DEFECT, _SEND_OPERATION, "dispatch fence unavailable"),
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _send_retry(FailureKind.AVAILABILITY, "message dispatch checkpoint is unreadable")
    provider_id = decision.marker.provider_id if decision.marker else ""
    if decision.kind == DecisionKind.READ_BACK_REQUIRED or (
        decision.kind == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED and provider_id
    ):
        return await _read_back_sent_message(client, call, provider_id)
    prior_sends = decision.prior_send_upper_bound
    credentials, credential_failure, cause = await client.resolve_credentials(call, _SEND_OPERATION)
    if credential_failure:
        if prior_sends:
            return _send_uncertain(call, "earlier message send may have succeeded")
        try:
            await fence.record_not_sent()
        except (CheckpointError, DispatchNotAllowedError):
            return _send_retry(FailureKind.AVAILABILITY, "credential checkpoint unavailable")
        if _is_terminal_credential_error(cause):
            return MutationAttempt.branch_result("defect", empty, Receipt(), credential_failure)
        return MutationAttempt.retry(credential_failure)
    assert credentials is not None
    path = "/channels/alt:address:" + quote(input.channel_address, safe="-._~$&+=:@") + "/messages"
    payload = {"to": input.to, "body": build_reply_html(input.text), "text": input.text}
    if input.subject:
        payload["subject"] = input.subject
    if input.author_id:
        payload["author_id"] = input.author_id
    final_send = prior_sends + 1 >= call.max_sends

    async def exchange(deadline: datetime) -> Exchange:
        return await client.exchange(
            credentials, _SEND_OPERATION, "POST", path, payload=payload, deadline=deadline
        )

    try:
        result = await fence.dispatch(exchange)
    except (CheckpointError, InsufficientAttemptTimeError):
        return _send_retry(FailureKind.AVAILABILITY, "message was not sent before checkpoint")
    except (DispatchNotAllowedError, TimeoutError):
        return _send_uncertain(call, "message dispatch outcome is unknown")
    if result.outcome == "succeeded":
        try:
            uid = _text(decode_json(result.body), "message_uid")
        except (ValueError, TypeError):
            uid = ""
        if _MESSAGE_UID.fullmatch(uid):
            try:
                await fence.record_provider_id(uid)
            except CheckpointError:
                # Front already confirmed acceptance.
                pass
            return _sent(call, uid)
    if 200 <= result.status < 300:
        if final_send:
            return _send_uncertain(call, "Front accepted the message without a usable UID")
        return _send_retry(FailureKind.PROTOCOL, "Front accepted the message without a usable UID")
    assert result.error is not None
    if result.outcome in ("notSent", "rateLimited") or (
        result.outcome == "unconfirmed" and result.status == 503
    ):
        if not await _record_resend(fence):
            return _send_retry(FailureKind.AVAILABILITY, "resend checkpoint unavailable")
        return MutationAttempt.retry(result.error, result.retry_after)
    if result.outcome == "defect":
        if prior_sends:
            return _send_uncertain(call, "an earlier message send may have succeeded")
        return MutationAttempt.branch_result("defect", empty, Receipt(), result.error)
    if result.outcome in ("rejected", "notFound") and not prior_sends and _definite_refusal(result):
        if not await _record_resend(fence):
            return _send_retry(FailureKind.AVAILABILITY, "refusal checkpoint is unavailable")
        return MutationAttempt.branch_result(
            "providerRejected", empty, receipt(call), result.error
        )
    if result.outcome in ("unconfirmed", "rejected", "notFound") and not final_send:
        return MutationAttempt.retry(result.error, result.retry_after)
    return _send_uncertain(call, "message outcome is unknown after the send cap")


async def _read_back_sent_message(client: Client, call: Call, uid: str) -> MutationAttempt[SentMessage]:
    if not _MESSAGE_UID.fullmatch(uid):
        return _send_uncertain(call, "prior message has no valid UID for read-back", uid)
    credentials, credential_failure, cause = await client.resolve_credentials(call, _SEND_OPERATION)
    if credential_failure:
        if _is_terminal_credential_error(cause):
            return _send_uncertain(
                call, "Front credentials require reconnection before message read-back", uid
            )
        return MutationAttempt.retry(credential_failure)
    assert credentials is not None
    result = await client.exchange(credentials, _SEND_OPERATION, "GET", "/messages/alt:uid:" + uid)
    if result.outcome == "succeeded":
        return _sent(call, uid)
    if result.retryable or result.outcome == "notFound":
        assert result.error is not None
        return MutationAttempt.retry(result.error, result.retry_after)
    return _send_uncertain(call, "Front could not confirm the accepted message", uid)


def _definite_refusal(result: Exchange) -> bool:
    if result.status not in _REFUSAL_STATUSES or result.is_error_body_unreadable:
        return False
    try:
        document = decode_json(result.body)
        envelope = document.get("_error")
        return (
            isinstance(envelope, dict)
            and type(envelope.get("status")) is int
            and envelope["status"] == result.status
            and bool(_text(envelope, "title"))
            and bool(_text(envelope, "message"))
            and document.get("uid") is None
            and document.get("message_uid") is None
        )
    except (ValueError, TypeError):
        return False


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


def _sent(call: Call, uid: str) -> MutationAttempt[SentMessage]:
    return MutationAttempt.branch_result("sent", SentMessage(uid), receipt(call, uid))


def _send_retry(kind: FailureKind, message: str) -> MutationAttempt[SentMessage]:
    return MutationAttempt.retry(failure(kind, _SEND_OPERATION, message))


def _send_uncertain(call: Call, message: str, uid: str = "") -> MutationAttempt[SentMessage]:
    return MutationAttempt.uncertain(
        SentMessage(uid),
        failure(FailureKind.AVAILABILITY, _SEND_OPERATION, message),
        receipt(call, uid),
    )


def _valid_send(input: SendNewMessageInput) -> bool:
    return (
        _bounded_text(input.channel_address, 254, "/?#\r\n\t ", required=True)
        and input.to is not None
        and 0 < len(input.to) <= 100
        and all(_bounded_text(value, 254, "\r\n", required=True) for value in input.to)
        and _bounded_text(input.text, _MAX_REPLY_TEXT_BYTES, "", required=True)
        and bool(input.text.strip())
        and _bounded_text(input.subject, 998, "")
        and (not input.author_id or _valid_id(input.author_id, "teammate"))
    )


def _bounded_text(value: str, limit: int, forbidden: str, *, required: bool = False) -> bool:
    try:
        return (
            isinstance(value, str)
            and (not required or bool(value))
            and len(value.encode()) <= limit
            and not any(character in value for character in forbidden)
        )
    except UnicodeEncodeError:
        return False
