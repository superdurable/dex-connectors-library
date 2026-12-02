# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Microsoft Teams Query and single-dispatch Mutation operations."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from functools import partial
from typing import Any, Never, TypeVar
from urllib.parse import unquote, urlsplit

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
    ReauthorizationRequiredError,
    Receipt,
    RejectedCredentialRefreshingProvider,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions
from .client import (
    CHANNEL_ID,
    CHAT_ID,
    MESSAGE_ID,
    TEAM_ID,
    Client,
    Exchange,
    channel_messages_path,
    decode_message,
    extract_message_text,
    safe_token_url,
    thread_replies_path,
    valid_message_id,
    valid_team_channel,
)
from .models import (
    Channel,
    Chat,
    GetChannelInput,
    GetChannelMessageInput,
    GetChatInput,
    ListChannelMessagesInput,
    ListChannelMessagesOutput,
    ListChannelsInput,
    ListChannelsOutput,
    ListChatsInput,
    ListChatsOutput,
    ListThreadRepliesInput,
    ListThreadRepliesOutput,
    Message,
    PostChannelMessageInput,
    PostChatMessageInput,
    PostMessageOutput,
    PostThreadReplyInput,
)

# Only these statuses prove Graph refused a write; every other status is an unknown outcome.
_CONCLUSIVE_REJECTION_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _empty_receipt() -> Receipt:
    return Receipt()


def _accepted_message_id(body: bytes) -> str:
    """Return the body's message ID when it matches Graph's format, whatever the other fields hold."""
    try:
        resource = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return ""
    if not isinstance(resource, dict):
        return ""
    message_id = resource.get("id")
    return message_id if isinstance(message_id, str) and MESSAGE_ID.fullmatch(message_id) else ""


def _go_json_body(value: object) -> bytes:
    encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    for character, escaped in (
        ("<", "\\u003c"),
        (">", "\\u003e"),
        ("&", "\\u0026"),
        ("\u2028", "\\u2028"),
        ("\u2029", "\\u2029"),
    ):
        encoded = encoded.replace(character, escaped)
    return encoded.encode()


def _failure(client: Client, operation: str, kind: FailureKind, message: str) -> Failure:
    return client.failure(operation, kind, message)


def _status_failure_kind(status: int) -> FailureKind:
    return {
        400: FailureKind.VALIDATION,
        413: FailureKind.VALIDATION,
        422: FailureKind.VALIDATION,
        401: FailureKind.AUTHENTICATION,
        403: FailureKind.AUTHORIZATION,
        404: FailureKind.NOT_FOUND,
        410: FailureKind.NOT_FOUND,
        409: FailureKind.CONFLICT,
        412: FailureKind.CONFLICT,
        429: FailureKind.RATE_LIMIT,
    }.get(status, FailureKind.PROVIDER_REJECTION)


def _rejection(client: Client, operation: str, subject: str, exchange: Exchange) -> Failure:
    message = (
        f"Microsoft Graph rejected the {subject} with HTTP {exchange.status}"
        f"{client.error_code_suffix(exchange)}"
    )
    if exchange.status == 401:
        message += "; reconnect the connection"
    elif exchange.status == 403:
        message += (
            "; the connected account must belong to the team, channel, or chat, and the app needs "
            "every requested Graph permission, with administrator consent for ChannelMessage.Read.All"
        )
    return _failure(client, operation, _status_failure_kind(exchange.status), message)


def _read_classification(
    client: Client, operation: str, subject: str, exchange: Exchange
) -> tuple[str, Failure | None, float]:
    if exchange.request_build_failed:
        return (
            "defect",
            _failure(
                client, operation, FailureKind.LOCAL_DEFECT, "Microsoft Graph request could not be built"
            ),
            0,
        )
    if exchange.error is not None:
        return (
            "retry",
            _failure(
                client,
                operation,
                FailureKind.TRANSPORT,
                f"Microsoft Graph {subject} is temporarily unavailable",
            ),
            0,
        )
    status = exchange.status
    if status == 404:
        return "notFound", _rejection(client, operation, subject, exchange), 0
    if status == 429:
        return (
            "retry",
            _failure(client, operation, FailureKind.RATE_LIMIT, f"Microsoft Graph throttled the {subject}"),
            client.retry_after(exchange),
        )
    if status == 408 or (status >= 500 and status != 501):
        return (
            "retry",
            _failure(
                client,
                operation,
                FailureKind.AVAILABILITY,
                f"Microsoft Graph {subject} is temporarily unavailable "
                f"(HTTP {status}{client.error_code_suffix(exchange)})",
            ),
            client.retry_after(exchange),
        )
    if status >= 400:
        return "providerRejected", _rejection(client, operation, subject, exchange), 0
    if not 200 <= status < 300:
        return (
            "invalidResponse",
            _failure(
                client,
                operation,
                FailureKind.PROTOCOL,
                f"Microsoft Graph returned unexpected HTTP {status} for the {subject}",
            ),
            0,
        )
    if exchange.body_read_failed:
        return (
            "retry",
            _failure(
                client,
                operation,
                FailureKind.TRANSPORT,
                f"Microsoft Graph {subject} response was interrupted",
            ),
            0,
        )
    if exchange.body_too_large:
        return (
            "invalidResponse",
            _failure(
                client,
                operation,
                FailureKind.RESPONSE_TOO_LARGE,
                f"Microsoft Graph {subject} response exceeds the configured size limit",
            ),
            0,
        )
    if exchange.reflects_secret:
        return (
            "invalidResponse",
            _failure(
                client,
                operation,
                FailureKind.PROTOCOL,
                f"Microsoft Graph {subject} response contains credential material",
            ),
            0,
        )
    return "read", None, 0


def _write_classification(
    client: Client, operation: str, subject: str, exchange: Exchange
) -> tuple[str, Failure | None, float]:
    if exchange.request_build_failed:
        return (
            "defect",
            _failure(
                client, operation, FailureKind.LOCAL_DEFECT, "Microsoft Graph request could not be built"
            ),
            0,
        )
    if exchange.error is not None:
        if not exchange.dispatched:
            return (
                "notApplied",
                _failure(
                    client,
                    operation,
                    FailureKind.TRANSPORT,
                    f"Microsoft Graph could not be reached, so no {subject} was sent",
                ),
                0,
            )
        return (
            "ambiguous",
            _failure(
                client, operation, FailureKind.TRANSPORT, f"Microsoft Graph {subject} outcome is unknown"
            ),
            0,
        )
    status = exchange.status
    if 200 <= status < 300:
        # Graph stored the message even when its response is unusable.
        if exchange.body_read_failed:
            return (
                "acceptedUnreadable",
                _failure(
                    client,
                    operation,
                    FailureKind.TRANSPORT,
                    f"Microsoft Graph accepted the {subject} but its response was interrupted",
                ),
                0,
            )
        if exchange.body_too_large:
            return (
                "acceptedUnreadable",
                _failure(
                    client,
                    operation,
                    FailureKind.RESPONSE_TOO_LARGE,
                    f"Microsoft Graph accepted the {subject} but its response exceeds "
                    "the configured size limit",
                ),
                0,
            )
        if exchange.reflects_secret:
            return (
                "acceptedUnreadable",
                _failure(
                    client,
                    operation,
                    FailureKind.PROTOCOL,
                    f"Microsoft Graph accepted the {subject} but its response contains credential material",
                ),
                0,
            )
        return "accepted", None, 0
    if status == 429:
        return (
            "notApplied",
            _failure(
                client,
                operation,
                FailureKind.RATE_LIMIT,
                f"Microsoft Graph throttled the {subject} before storing it",
            ),
            client.retry_after(exchange),
        )
    if status == 503:
        return (
            "notApplied",
            _failure(
                client,
                operation,
                FailureKind.AVAILABILITY,
                f"Microsoft Graph could not accept the {subject} while unavailable (HTTP 503)",
            ),
            client.retry_after(exchange),
        )
    if status in _CONCLUSIVE_REJECTION_STATUSES:
        return "rejected", _rejection(client, operation, subject, exchange), 0
    return (
        "ambiguous",
        _failure(
            client,
            operation,
            FailureKind.AVAILABILITY,
            f"Microsoft Graph {subject} outcome is unknown after HTTP {status}"
            f"{client.error_code_suffix(exchange)}",
        ),
        client.retry_after(exchange),
    )


def _same_collection_link(client: Client, link: str, path: str) -> bool:
    if len(link.encode()) > 4096 or not safe_token_url(link):
        return False
    try:
        parsed = urlsplit(link)
        endpoint = urlsplit(client.endpoint)
        path_matches = (
            unquote(parsed.path, errors="strict").casefold() == (unquote(endpoint.path) + path).casefold()
        )
    except ValueError:
        return False
    return bool(
        parsed.scheme == endpoint.scheme
        and parsed.netloc.lower() == endpoint.netloc.lower()
        and parsed.username is None
        and not parsed.fragment
        and not re.search(r"%(?![0-9a-fA-F]{2})", parsed.path)
        and path_matches
    )


class ListThreadRepliesOperation:
    """Read one bounded page of channel message replies."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the stable listThreadReplies definition."""
        return definitions.LIST_THREAD_REPLIES_DEFINITION

    async def invoke(
        self, call: Call, input: ListThreadRepliesInput
    ) -> QueryAttempt[ListThreadRepliesOutput]:
        """Validate a reply cursor and read the selected page."""
        client = self.client
        output = ListThreadRepliesOutput()
        team_id, channel_id, message_id = (
            input.team_id.strip(),
            input.channel_id.strip(),
            input.message_id.strip(),
        )
        try:
            valid_team_channel(team_id, channel_id)
            valid_message_id("messageId", message_id)
            page_size = input.page_size or 20
            if type(page_size) is not int or not 1 <= page_size <= 50:
                raise ValueError("pageSize must be from 1 to 50")
            maximum = input.max_text_characters or 4000
            if type(maximum) is not int or not 1 <= maximum <= 100000:
                raise ValueError("maxTextCharacters must be from 1 to 100000")
            path = thread_replies_path(team_id, channel_id, message_id)
            if input.cursor and not _same_collection_link(client, input.cursor, path):
                raise ValueError("cursor must be a nextCursor returned for the same thread")
        except ValueError as error:
            return QueryAttempt.branch_result(
                "defect",
                output,
                _empty_receipt(),
                _failure(client, "listThreadReplies", FailureKind.VALIDATION, str(error)),
            )
        try:
            credentials = await client.resolve_credentials(call)
        except Exception as error:
            credential_failure = _failure(
                client,
                "listThreadReplies",
                FailureKind.AUTHENTICATION,
                "Microsoft Teams connection credentials are unavailable; reconnect the connection"
                if isinstance(error, ReauthorizationRequiredError)
                else "Microsoft Teams connection credentials are temporarily unavailable",
            )
            return (
                QueryAttempt.branch_result("defect", output, _empty_receipt(), credential_failure)
                if isinstance(error, ReauthorizationRequiredError)
                else QueryAttempt.retry(credential_failure)
            )
        exchange, _ = await client.exchange(
            call,
            credentials,
            "GET",
            path,
            absolute_url=input.cursor,
            query=None if input.cursor else {"$top": str(page_size)},
        )
        classification, failure, delay = _read_classification(
            client, "listThreadReplies", "thread replies", exchange
        )
        receipt = client.receipt(call, exchange, message_id)
        if classification == "retry":
            assert failure is not None
            return QueryAttempt.retry(failure, delay)
        if classification != "read":
            return QueryAttempt.branch_result(classification, output, receipt, failure)
        try:
            collection = json.loads(exchange.body)
            if not isinstance(collection, dict) or not isinstance(collection.get("value"), list):
                raise ValueError("the body is not a chatMessage collection")
            replies = tuple(decode_message(resource, maximum) for resource in collection["value"])
            next_link = collection.get("@odata.nextLink") or ""
            if not isinstance(next_link, str) or (
                next_link and not _same_collection_link(client, next_link, path)
            ):
                raise ValueError("the next-page link does not name this thread on the Graph endpoint")
            output = ListThreadRepliesOutput(replies=replies, next_cursor=next_link)
        except (ValueError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as error:
            return QueryAttempt.branch_result(
                "invalidResponse",
                ListThreadRepliesOutput(),
                receipt,
                _failure(
                    client,
                    "listThreadReplies",
                    FailureKind.PROTOCOL,
                    "Microsoft Graph returned an invalid reply page: " + str(error),
                ),
            )
        return QueryAttempt.branch_result("read", output, receipt)


@dataclass(frozen=True)
class _Post:
    operation: str
    subject: str
    path: str
    read_back_path: str
    read_back_reply_to_id: str
    body: dict[str, Any]
    comparison_text: str
    requested: PostMessageOutput


def _content(
    content: str, content_type: str | None, importance: str | None, subject: str, maximum_bytes: int
) -> tuple[dict[str, Any], str]:
    content_type = content_type or "text"
    if content_type not in ("text", "html"):
        raise ValueError("contentType must be text or html")
    if importance not in (None, "", "normal", "high", "urgent"):
        raise ValueError("importance must be normal, high, or urgent")
    if not content.strip():
        raise ValueError("content is required")
    if "\r" in subject or "\n" in subject:
        raise ValueError("subject must be one line")
    if len(subject) > 1024:
        raise ValueError("subject must be at most 1024 characters")
    if len(content.encode()) + len(subject.encode()) > maximum_bytes:
        raise ValueError(
            f"content and subject exceed the connection's maxMessageBytes limit of {maximum_bytes} bytes"
        )
    text = extract_message_text(content_type, content)
    if not text.strip():
        raise ValueError("content has no visible text")
    body: dict[str, Any] = {"body": {"contentType": content_type, "content": content}}
    if subject:
        body["subject"] = subject
    if importance:
        body["importance"] = importance
    return body, " ".join(text.split())


def _posted_output(requested: PostMessageOutput, message: Message, confirmed: bool) -> PostMessageOutput:
    return replace(
        requested,
        message_id=message.id,
        created_at=message.created_at,
        sender=message.sender,
        web_url=message.web_url,
        is_confirmed_by_read_back=confirmed,
    )


class _PostOperation:
    def __init__(self, client: Client) -> None:
        self.client = client

    async def _send(self, call: Call, post: _Post) -> MutationAttempt[PostMessageOutput]:
        """Resend an unknown outcome while possible sends stay below `call.max_sends`.

        A post that can be read back is looked for before each resend and at
        the cap; otherwise uncertain is selected at the cap.
        """
        client = self.client
        try:
            fence = Fence(call, timedelta(seconds=30), max_sends=call.max_sends)
            decision = await fence.decide()
        except Exception:
            return MutationAttempt.branch_result(
                "defect",
                post.requested,
                _empty_receipt(),
                _failure(
                    client,
                    post.operation,
                    FailureKind.LOCAL_DEFECT,
                    "Microsoft Teams dispatch fence could not be constructed",
                ),
            )
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                _failure(
                    client,
                    post.operation,
                    FailureKind.AVAILABILITY,
                    "the Microsoft Teams dispatch checkpoint is unreadable; "
                    "no message was sent in this attempt",
                )
            )
        # This attempt's send is the last one the cap allows when no further send remains.
        can_resend_unknown_outcome = decision.prior_send_upper_bound + 1 < call.max_sends
        # An earlier send may have posted, so a refusal or local failure now cannot prove nothing changed.
        has_possible_earlier_send = decision.prior_send_upper_bound > 0
        try:
            credentials = await client.resolve_credentials(call)
        except Exception as error:
            must_reauthorize = isinstance(error, ReauthorizationRequiredError)
            message = (
                "Microsoft Teams connection credentials are unavailable; reconnect the connection"
                if must_reauthorize
                else "Microsoft Teams connection credentials are temporarily unavailable"
            )
            failure = _failure(client, post.operation, FailureKind.AUTHENTICATION, message)
            # notSent after a possible earlier send would let the next attempt skip read-back.
            if decision.kind == DecisionKind.SEND_ALLOWED and not has_possible_earlier_send:
                try:
                    await fence.record_not_sent()
                except Exception:
                    failure = replace(
                        failure, message=failure.message + "; the not-sent checkpoint also failed"
                    )
            if not must_reauthorize:
                return MutationAttempt.retry(failure)
            if has_possible_earlier_send:
                return MutationAttempt.uncertain(post.requested, failure, _empty_receipt())
            return MutationAttempt.branch_result("defect", post.requested, _empty_receipt(), failure)
        saved_message_id = decision.marker.provider_id if decision.marker else ""
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            reconciled, _ = await self._reconcile(call, credentials, post, saved_message_id, False)
            return reconciled
        # SEND_ALLOWED after a canResend marker can follow an earlier unknown send, so it reads back too.
        # A saved message ID proves Graph stored an earlier post, so it is read back and never resent.
        if (has_possible_earlier_send or saved_message_id) and (post.read_back_path or saved_message_id):
            reconciled, should_resend = await self._reconcile(call, credentials, post, saved_message_id, True)
            if not should_resend:
                return reconciled
        payload = _go_json_body(post.body)
        observed_statuses: list[int] = []
        has_send_started = False

        async def send_post(deadline: datetime) -> tuple[Exchange, Any]:
            nonlocal has_send_started
            has_send_started = True
            return await client.exchange(
                call,
                credentials,
                "POST",
                post.path,
                payload,
                retry_rejected=False,
                timeout=max(0, (deadline - datetime.now(UTC)).total_seconds()),
                observed_statuses=observed_statuses,
            )

        try:
            exchange, credentials = await fence.dispatch(send_post)
        except Exception as error:
            # A Fence error raised before the POST started, such as a failed notSent write, sent nothing.
            if not has_send_started or isinstance(
                error, (CheckpointError, InsufficientAttemptTimeError, DispatchNotAllowedError)
            ):
                return MutationAttempt.retry(
                    _failure(
                        client,
                        post.operation,
                        FailureKind.AVAILABILITY,
                        f"the {post.subject} was not sent before the dispatch deadline",
                    )
                )
            if any(200 <= status < 300 for status in observed_statuses):
                return self._retry_read_back_or_select_uncertain(
                    post,
                    False,
                    _failure(
                        client,
                        post.operation,
                        FailureKind.TRANSPORT,
                        f"Microsoft Graph accepted the {post.subject} but its response was interrupted",
                    ),
                    _empty_receipt(),
                )
            return self._resend_or_select_uncertain(
                post,
                can_resend_unknown_outcome,
                _failure(
                    client,
                    post.operation,
                    FailureKind.TRANSPORT,
                    "Microsoft Teams message dispatch outcome is unknown",
                ),
                0,
                _empty_receipt(),
            )
        if exchange.status == 401 and isinstance(client.credentials, RejectedCredentialRefreshingProvider):
            from dex_connectors.sdk import resolve_credential_after_rejection

            try:
                replacement = await resolve_credential_after_rejection(
                    client.credentials, call, client.refresh_driver
                )
                if replacement.access_token.reveal() != credentials.access_token.reveal():
                    failure = _failure(
                        client,
                        post.operation,
                        FailureKind.AUTHENTICATION,
                        "Microsoft Graph rejected the access token; the refreshed credential "
                        "will be used on the next attempt",
                    )
                    try:
                        await fence.record_can_resend()
                    except Exception:
                        failure = replace(
                            failure, message=failure.message + "; the safe-resend checkpoint failed"
                        )
                    return MutationAttempt.retry(failure)
            except Exception:
                pass
        category, write_failure, delay = _write_classification(client, post.operation, post.subject, exchange)
        failure = write_failure or _failure(
            client, post.operation, FailureKind.PROTOCOL, "Microsoft Graph response is invalid"
        )
        receipt = client.receipt(call, exchange)
        if category == "accepted":
            message_id = _accepted_message_id(exchange.body)
            is_message_id_saved = False
            if message_id:
                try:
                    await fence.record_provider_id(message_id)
                    is_message_id_saved = True
                except Exception:
                    pass  # Without a saved ID the post cannot be read back, so uncertain is selected below.
                try:
                    decoded_message = decode_message(json.loads(exchange.body))
                    return MutationAttempt.branch_result(
                        "sent",
                        _posted_output(post.requested, decoded_message, False),
                        client.receipt(call, exchange, decoded_message.id),
                    )
                except (ValueError, TypeError, KeyError, AttributeError, UnicodeDecodeError):
                    pass
            return self._retry_read_back_or_select_uncertain(
                post,
                is_message_id_saved,
                _failure(
                    client,
                    post.operation,
                    FailureKind.PROTOCOL,
                    f"Microsoft Graph accepted the {post.subject} but returned an unusable message",
                ),
                receipt,
            )
        elif category == "acceptedUnreadable":
            return self._retry_read_back_or_select_uncertain(post, False, failure, receipt)
        elif category == "notApplied":
            assert failure is not None
            try:
                await fence.record_can_resend()
            except Exception:
                failure = replace(failure, message=failure.message + "; the safe-resend checkpoint failed")
            return MutationAttempt.retry(failure, delay)
        elif category == "rejected":
            rejected_message_id = _accepted_message_id(exchange.body)
            if rejected_message_id:
                # A message ID in a refusal shows Graph stored the post, so it is never resent.
                is_message_id_saved = False
                try:
                    await fence.record_provider_id(rejected_message_id)
                    is_message_id_saved = True
                except Exception:
                    pass  # Without a saved ID the post cannot be read back, so uncertain is selected.
                return self._retry_read_back_or_select_uncertain(
                    post,
                    is_message_id_saved,
                    _failure(
                        client,
                        post.operation,
                        FailureKind.PROTOCOL,
                        f"Microsoft Graph refused the {post.subject} but returned a message ID",
                    ),
                    receipt,
                )
            if has_possible_earlier_send:
                failure = replace(
                    failure,
                    message=failure.message
                    + f"; an earlier attempt of this Step may have sent the {post.subject}",
                )
                return MutationAttempt.uncertain(post.requested, failure, receipt)
            try:
                await fence.record_can_resend()
            except Exception:
                pass  # The refusal ends the Step, so a lost checkpoint cannot cause a resend.
            return MutationAttempt.branch_result("providerRejected", post.requested, receipt, failure)
        elif category == "defect":
            if has_possible_earlier_send:
                return MutationAttempt.uncertain(post.requested, failure, receipt)
            return MutationAttempt.branch_result("defect", post.requested, receipt, failure)
        return self._resend_or_select_uncertain(post, can_resend_unknown_outcome, failure, delay, receipt)

    def _resend_or_select_uncertain(
        self,
        post: _Post,
        can_resend_unknown_outcome: bool,
        failure: Failure,
        delay: float,
        receipt: Receipt,
    ) -> MutationAttempt[PostMessageOutput]:
        """Retry an unknown outcome; a readable post is read back first on the next attempt."""
        if post.read_back_path:
            # The claim stays the last marker, so the next attempt counts this send and reads back.
            return MutationAttempt.retry(failure, max(delay, 5))
        if can_resend_unknown_outcome:
            return MutationAttempt.retry(failure, delay)
        failure = replace(
            failure,
            message=failure.message + f"; the send cap is reached, so the {post.subject} is not sent again",
        )
        return MutationAttempt.uncertain(post.requested, failure, receipt)

    def _retry_read_back_or_select_uncertain(
        self, post: _Post, is_message_id_saved: bool, failure: Failure, receipt: Receipt
    ) -> MutationAttempt[PostMessageOutput]:
        """Never resend a post Graph stored; retry only to read a saved message ID back."""
        if is_message_id_saved and post.read_back_path:
            suffix = "; the next attempt reads the stored message back by its ID"
            return MutationAttempt.retry(replace(failure, message=failure.message + suffix))
        suffix = f"; Graph stored the {post.subject}, so it is not sent again"
        failure = replace(failure, message=failure.message + suffix)
        return MutationAttempt.uncertain(post.requested, failure, receipt)

    async def _reconcile(
        self, call: Call, credentials: Any, post: _Post, provider_id: str, is_resend_allowed: bool
    ) -> tuple[MutationAttempt[PostMessageOutput], bool]:
        """Read the provider only.

        When `is_resend_allowed`, a definite absence or an inconclusive
        listing returns `True` as the second value instead of a final uncertain.
        """
        client = self.client
        if not post.read_back_path:
            return MutationAttempt.uncertain(
                post.requested,
                _failure(
                    client,
                    post.operation,
                    FailureKind.TRANSPORT,
                    f"an earlier attempt of this Step may have sent the {post.subject}, "
                    "and the connection cannot read it back, so it is not sent again",
                ),
                client.receipt(call, Exchange()),
            ), False
        if provider_id and not MESSAGE_ID.fullmatch(provider_id):
            return MutationAttempt.uncertain(
                post.requested,
                _failure(
                    client,
                    post.operation,
                    FailureKind.PROTOCOL,
                    "the earlier Microsoft Teams message has an invalid provider ID",
                ),
                _empty_receipt(),
            ), False
        path = post.read_back_path + ("/" + provider_id if provider_id else "")
        exchange, _ = await client.exchange(
            call, credentials, "GET", path, query=None if provider_id else {"$top": "50"}
        )
        category, failure, delay = _read_classification(
            client, post.operation, post.subject + " read-back", exchange
        )
        receipt = client.receipt(call, exchange, provider_id)
        if category == "retry":
            assert failure is not None
            return MutationAttempt.retry(failure, delay), False
        if provider_id:
            if category == "read":
                try:
                    resource = json.loads(exchange.body)
                    if resource["id"] == provider_id:
                        decoded_message = decode_message(resource)
                        return MutationAttempt.branch_result(
                            "sent", _posted_output(post.requested, decoded_message, True), receipt
                        ), False
                except (ValueError, TypeError, KeyError, UnicodeDecodeError, json.JSONDecodeError):
                    pass
            return MutationAttempt.uncertain(
                post.requested,
                _failure(
                    client,
                    post.operation,
                    FailureKind.PROTOCOL,
                    "the earlier Microsoft Teams message could not be confirmed by its provider ID",
                ),
                receipt,
            ), False
        if category != "read":
            assert failure is not None
            return MutationAttempt.uncertain(
                post.requested,
                _failure(
                    client,
                    post.operation,
                    failure.kind,
                    f"an earlier attempt of this Step sent the {post.subject} and it could not "
                    f"be read back, so it is not sent again: {failure.message}",
                ),
                receipt,
            ), is_resend_allowed
        try:
            collection = json.loads(exchange.body)
            if not isinstance(collection, dict) or not isinstance(collection.get("value"), list):
                raise ValueError("invalid collection")
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            return MutationAttempt.uncertain(
                post.requested,
                _failure(
                    client,
                    post.operation,
                    FailureKind.PROTOCOL,
                    f"an earlier attempt of this Step sent the {post.subject}, "
                    "and the messages read back are invalid",
                ),
                receipt,
            ), is_resend_allowed
        first_attempt = (
            getattr(
                call.context,
                "first_attempt_at",
                getattr(call.context, "fixed_clock", datetime.min.replace(tzinfo=UTC)),
            )
            if call.context
            else datetime.min.replace(tzinfo=UTC)
        )
        matches: list[Message] = []
        for resource in collection["value"]:
            if (
                not isinstance(resource, dict)
                or not MESSAGE_ID.fullmatch(str(resource.get("id") or ""))
                or resource.get("messageType") != "message"
                or resource.get("deletedDateTime") is not None
            ):
                continue
            identity = resource.get("from")
            body = resource.get("body")
            if (
                not isinstance(identity, dict)
                or not isinstance(identity.get("user"), dict)
                or not isinstance(body, dict)
            ):
                continue
            try:
                from .client import _parse_go_time

                created_at = _parse_go_time(resource.get("createdDateTime"), "createdDateTime")
            except ValueError:
                continue
            if (
                created_at < first_attempt - timedelta(minutes=1)
                or (resource.get("replyToId") or "") != post.read_back_reply_to_id
                or str(resource.get("subject") or "").strip() != str(post.body.get("subject") or "").strip()
            ):
                continue
            if (
                " ".join(
                    extract_message_text(
                        str(body.get("contentType") or ""), str(body.get("content") or "")
                    ).split()
                )
                != post.comparison_text
            ):
                continue
            try:
                matches.append(decode_message(resource))
            except ValueError:
                continue
        if len(matches) == 1:
            return MutationAttempt.branch_result(
                "sent",
                _posted_output(post.requested, matches[0], True),
                client.receipt(call, exchange, matches[0].id),
            ), False
        kind = FailureKind.TRANSPORT if not matches else FailureKind.CONFLICT
        reason = (
            "the newest messages show no match" if not matches else "several identical messages were found"
        )
        # Several matches mean a duplicate may already exist, so another send is never allowed.
        return MutationAttempt.uncertain(
            post.requested,
            _failure(
                client,
                post.operation,
                kind,
                f"an earlier attempt of this Step sent the {post.subject} without a confirmed outcome, "
                f"and {reason}, so it is not sent again",
            ),
            receipt,
        ), is_resend_allowed and not matches


class PostChannelMessageOperation(_PostOperation):
    """Post one top-level Teams channel message."""

    def definition(self) -> MutationDefinition:
        """Return the stable postChannelMessage definition."""
        return definitions.POST_CHANNEL_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PostChannelMessageInput) -> IdempotencyKey:
        """Correlate the call without sending this key to Graph."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PostChannelMessageInput) -> MutationAttempt[PostMessageOutput]:
        """Validate and fence one channel post."""
        team_id, channel_id = input.team_id.strip(), input.channel_id.strip()
        requested = PostMessageOutput(team_id=team_id, channel_id=channel_id)
        try:
            valid_team_channel(team_id, channel_id)
            body, comparison = _content(
                input.content,
                input.content_type,
                input.importance,
                input.subject.strip(),
                self.client.max_message_bytes,
            )
        except ValueError as error:
            return MutationAttempt.branch_result(
                "defect",
                requested,
                _empty_receipt(),
                _failure(self.client, "postChannelMessage", FailureKind.VALIDATION, str(error)),
            )
        path = channel_messages_path(team_id, channel_id)
        return await self._send(
            call, _Post("postChannelMessage", "channel message", path, path, "", body, comparison, requested)
        )


class PostThreadReplyOperation(_PostOperation):
    """Post one reply to a Teams channel thread."""

    def definition(self) -> MutationDefinition:
        """Return the stable postThreadReply definition."""
        return definitions.POST_THREAD_REPLY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PostThreadReplyInput) -> IdempotencyKey:
        """Correlate the call without sending this key to Graph."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PostThreadReplyInput) -> MutationAttempt[PostMessageOutput]:
        """Validate and fence one thread reply."""
        team_id, channel_id, message_id = (
            input.team_id.strip(),
            input.channel_id.strip(),
            input.message_id.strip(),
        )
        requested = PostMessageOutput(team_id=team_id, channel_id=channel_id, reply_to_id=message_id)
        try:
            valid_team_channel(team_id, channel_id)
            valid_message_id("messageId", message_id)
            body, comparison = _content(
                input.content, input.content_type, input.importance, "", self.client.max_message_bytes
            )
        except ValueError as error:
            return MutationAttempt.branch_result(
                "defect",
                requested,
                _empty_receipt(),
                _failure(self.client, "postThreadReply", FailureKind.VALIDATION, str(error)),
            )
        path = thread_replies_path(team_id, channel_id, message_id)
        return await self._send(
            call,
            _Post("postThreadReply", "thread reply", path, path, message_id, body, comparison, requested),
        )


class PostChatMessageOperation(_PostOperation):
    """Post one message to an existing Teams chat."""

    def definition(self) -> MutationDefinition:
        """Return the stable postChatMessage definition."""
        return definitions.POST_CHAT_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PostChatMessageInput) -> IdempotencyKey:
        """Correlate the call without sending this key to Graph."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PostChatMessageInput) -> MutationAttempt[PostMessageOutput]:
        """Validate and fence one chat post."""
        chat_id = input.chat_id.strip()
        requested = PostMessageOutput(chat_id=chat_id)
        try:
            if not CHAT_ID.fullmatch(chat_id):
                raise ValueError("chatId must be a chat ID such as 19:meeting_MjdhNjM4YzUtYzExZi00@thread.v2")
            body, comparison = _content(
                input.content, input.content_type, input.importance, "", self.client.max_message_bytes
            )
        except ValueError as error:
            return MutationAttempt.branch_result(
                "defect",
                requested,
                _empty_receipt(),
                _failure(self.client, "postChatMessage", FailureKind.VALIDATION, str(error)),
            )
        return await self._send(
            call,
            _Post(
                "postChatMessage",
                "chat message",
                f"/chats/{chat_id}/messages",
                "",
                "",
                body,
                comparison,
                requested,
            ),
        )


class ListChannelsOperation:
    """Read the visible channels of a team."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated read contract."""
        return definitions.LIST_CHANNELS_DEFINITION

    async def invoke(self, call: Call, input: ListChannelsInput) -> QueryAttempt[ListChannelsOutput]:
        """Classify the Graph request and validate its result."""
        operation, empty = "listChannels", ListChannelsOutput()
        if not TEAM_ID.fullmatch(input.team_id):
            return _read_defect(self.client, operation, empty, "teamId must be a team GUID")
        path = "/teams/" + input.team_id + "/channels"
        decode = partial(_decode_page, self.client, path, _decode_channel, ListChannelsOutput)
        return await _read_resource(
            self.client,
            call,
            operation,
            "channels",
            input.team_id,
            path,
            empty,
            "listed",
            decode,
            cursor=input.cursor,
        )


class GetChannelOperation:
    """Read channel metadata by Graph ID."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated read contract."""
        return definitions.GET_CHANNEL_DEFINITION

    async def invoke(self, call: Call, input: GetChannelInput) -> QueryAttempt[Channel]:
        """Classify the Graph request and validate its result."""
        operation, empty = "getChannel", Channel()
        try:
            valid_team_channel(input.team_id, input.channel_id)
        except ValueError as error:
            return _read_defect(self.client, operation, empty, str(error))
        path = "/teams/" + input.team_id + "/channels/" + input.channel_id
        return await _read_resource(
            self.client,
            call,
            operation,
            "channel",
            input.channel_id,
            path,
            empty,
            "found",
            partial(_decode_channel, expected_id=input.channel_id),
        )


class ListChannelMessagesOperation:
    """Read a page of root channel messages."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated read contract."""
        return definitions.LIST_CHANNEL_MESSAGES_DEFINITION

    async def invoke(
        self, call: Call, input: ListChannelMessagesInput
    ) -> QueryAttempt[ListChannelMessagesOutput]:
        """Classify the Graph request and validate its result."""
        operation, empty = "listChannelMessages", ListChannelMessagesOutput()
        try:
            valid_team_channel(input.team_id, input.channel_id)
            page_size = _read_limit(input.page_size, 20, 50, "pageSize")
            maximum = _read_limit(input.max_text_characters, 4000, 100000, "maxTextCharacters")
        except ValueError as error:
            return _read_defect(self.client, operation, empty, str(error))
        path = channel_messages_path(input.team_id, input.channel_id)
        decode = partial(
            _decode_page,
            self.client,
            path,
            partial(decode_message, max_text_characters=maximum),
            ListChannelMessagesOutput,
        )
        return await _read_resource(
            self.client,
            call,
            operation,
            "channel messages",
            input.channel_id,
            path,
            empty,
            "listed",
            decode,
            cursor=input.cursor,
            query={"$top": str(page_size)},
        )


class GetChannelMessageOperation:
    """Read a root channel message by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated read contract."""
        return definitions.GET_CHANNEL_MESSAGE_DEFINITION

    async def invoke(self, call: Call, input: GetChannelMessageInput) -> QueryAttempt[Message]:
        """Classify the Graph request and validate its result."""
        operation, empty = "getChannelMessage", Message()
        try:
            valid_team_channel(input.team_id, input.channel_id)
            valid_message_id("messageId", input.message_id)
            maximum = _read_limit(input.max_text_characters, 4000, 100000, "maxTextCharacters")
        except ValueError as error:
            return _read_defect(self.client, operation, empty, str(error))
        path = channel_messages_path(input.team_id, input.channel_id) + "/" + input.message_id
        return await _read_resource(
            self.client,
            call,
            operation,
            "channel message",
            input.message_id,
            path,
            empty,
            "found",
            partial(_decode_channel_message, input.message_id, maximum),
        )


class ListChatsOperation:
    """Read chat metadata for the signed-in user."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated read contract."""
        return definitions.LIST_CHATS_DEFINITION

    async def invoke(self, call: Call, input: ListChatsInput) -> QueryAttempt[ListChatsOutput]:
        """Classify the Graph request and validate its result."""
        path = "/me/chats"
        decode = partial(_decode_page, self.client, path, _decode_chat, ListChatsOutput)
        return await _read_resource(
            self.client,
            call,
            "listChats",
            "chats",
            "",
            path,
            ListChatsOutput(),
            "listed",
            decode,
            cursor=input.cursor,
        )


class GetChatOperation:
    """Read chat metadata by Graph ID."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated read contract."""
        return definitions.GET_CHAT_DEFINITION

    async def invoke(self, call: Call, input: GetChatInput) -> QueryAttempt[Chat]:
        """Classify the Graph request and validate its result."""
        operation, empty = "getChat", Chat()
        if not CHAT_ID.fullmatch(input.chat_id):
            return _read_defect(self.client, operation, empty, "chatId must be a Teams chat ID")
        path = "/me/chats/" + input.chat_id
        return await _read_resource(
            self.client,
            call,
            operation,
            "chat",
            input.chat_id,
            path,
            empty,
            "found",
            partial(_decode_chat, expected_id=input.chat_id),
        )


_ReadOutput = TypeVar("_ReadOutput")
_PageItem = TypeVar("_PageItem")


async def _read_resource(
    client: Client,
    call: Call,
    operation: str,
    subject: str,
    object_id: str,
    path: str,
    empty: _ReadOutput,
    success: str,
    decode: Callable[[object], _ReadOutput],
    *,
    cursor: str = "",
    query: dict[str, str] | None = None,
) -> QueryAttempt[_ReadOutput]:
    if cursor and not _same_collection_link(client, cursor, path):
        return _read_defect(client, operation, empty, "cursor must continue the same Graph collection")
    try:
        credentials = await client.resolve_credentials(call)
    except Exception as error:
        terminal = isinstance(error, ReauthorizationRequiredError)
        credential_problem = _failure(
            client,
            operation,
            FailureKind.AUTHENTICATION,
            "Microsoft Teams connection credentials are unavailable; reconnect the connection"
            if terminal
            else "Microsoft Teams connection credentials are temporarily unavailable",
        )
        if terminal:
            return QueryAttempt.branch_result("defect", empty, Receipt(), credential_problem)
        return QueryAttempt.retry(credential_problem)
    exchange, _ = await client.exchange(
        call, credentials, "GET", path, absolute_url=cursor, query=None if cursor else query
    )
    outcome, problem, delay = _read_classification(client, operation, subject, exchange)
    if outcome == "retry":
        assert problem is not None
        return QueryAttempt.retry(problem, delay)
    observed = Receipt() if outcome == "defect" else client.receipt(call, exchange, object_id)
    if outcome != "read":
        branch = "providerRejected" if operation == "listChats" and outcome == "notFound" else outcome
        return QueryAttempt.branch_result(branch, empty, observed, problem)
    try:
        value = decode(json.loads(exchange.body, parse_constant=_invalid_json_number))
    except (ValueError, TypeError, RecursionError):
        failure = _failure(
            client, operation, FailureKind.PROTOCOL, f"Microsoft Graph returned invalid {subject}"
        )
        return QueryAttempt.branch_result("invalidResponse", empty, observed, failure)
    return QueryAttempt.branch_result(success, value, observed)


def _read_defect(
    client: Client, operation: str, empty: _ReadOutput, message: str
) -> QueryAttempt[_ReadOutput]:
    return QueryAttempt.branch_result(
        "defect", empty, Receipt(), _failure(client, operation, FailureKind.VALIDATION, message)
    )


def _invalid_json_number(value: str) -> Never:
    raise ValueError("Microsoft Graph returned an invalid JSON number")


def _read_limit(value: int, default: int, maximum: int, field: str) -> int:
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError(f"{field} must be 1 through {maximum}")
    return value or default


def _decode_page(
    client: Client,
    path: str,
    decode: Callable[[object], _PageItem],
    output: Callable[[tuple[_PageItem, ...], str], _ReadOutput],
    value: object,
) -> _ReadOutput:
    if not isinstance(value, dict):
        raise ValueError("invalid Graph collection")
    document = {key.lower(): field for key, field in value.items()}
    items = document.get("value")
    cursor = _metadata_string(document, "@odata.nextlink")
    if not isinstance(items, list) or (cursor and not _same_collection_link(client, cursor, path)):
        raise ValueError("invalid Graph collection or continuation link")
    return output(tuple(decode(item) for item in items), cursor)


def _decode_channel(value: object, *, expected_id: str = "") -> Channel:
    document = _metadata(value)
    identifier = _metadata_string(document, "id")
    name = _metadata_string(document, "displayname")
    if not CHANNEL_ID.fullmatch(identifier) or not name or (expected_id and expected_id != identifier):
        raise ValueError("invalid channel metadata")
    return Channel(
        identifier,
        name,
        _metadata_string(document, "description"),
        _metadata_string(document, "membershiptype"),
    )


def _decode_chat(value: object, *, expected_id: str = "") -> Chat:
    document = _metadata(value)
    identifier = _metadata_string(document, "id")
    kind = _metadata_string(document, "chattype")
    if not CHAT_ID.fullmatch(identifier) or not kind or (expected_id and expected_id != identifier):
        raise ValueError("invalid chat metadata")
    return Chat(identifier, kind, _metadata_string(document, "topic"))


def _decode_channel_message(expected_id: str, maximum: int, value: object) -> Message:
    message = decode_message(value, maximum)
    if message.id != expected_id:
        raise ValueError("message ID does not match")
    return message


def _metadata(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("invalid metadata")
    return {key.lower(): field for key, field in value.items()}


def _metadata_string(value: dict[str, object], field: str) -> str:
    raw = value.get(field)
    if raw is None:
        return ""
    if not isinstance(raw, str):
        raise ValueError("invalid metadata field")
    return raw
