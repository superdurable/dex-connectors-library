# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Twilio send and status operations with Go-compatible outcome classification."""

import json
from dataclasses import replace
from datetime import timedelta
from typing import Literal, TypeVar
from urllib.parse import urlencode, urlsplit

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
    DELETE_MESSAGE_DEFINITION,
    GET_MESSAGE_DEFINITION,
    LIST_MESSAGES_DEFINITION,
    REDACT_MESSAGE_DEFINITION,
    SEND_MESSAGE_DEFINITION,
)
from .client import (
    _MESSAGE,
    _PHONE,
    Client,
    Exchange,
    error_code,
    failure,
    is_whatsapp,
    parse_sender,
    reject_invalid_json_constant,
    rejection,
    safe_address,
)
from .models import (
    DeletedMessage,
    DeleteMessageInput,
    GetMessageInput,
    ListMessagesInput,
    Message,
    MessagePage,
    RedactMessageInput,
    SendMessageInput,
)

# Only these statuses prove Twilio refused a send; other 4xx statuses leave the outcome unknown.
_DEFINITE_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _message_sid(body: bytes) -> str:
    """Return the top-level sid of a response body, or empty when it has none."""
    try:
        resource = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return ""
    sid = resource.get("sid") if isinstance(resource, dict) else None
    return sid if isinstance(sid, str) else ""


def _send_form(client: Client, input: SendMessageInput) -> tuple[list[tuple[str, str]], Message]:
    recipient = input.to.strip()
    if not _PHONE.fullmatch(recipient) and not is_whatsapp(recipient):
        raise ValueError("recipient must be an E.164 phone number or a whatsapp:+E.164 address")
    sender, service = parse_sender(input.sender) if input.sender.strip() else client.default_sender
    if not sender and not service:
        raise ValueError("sender is required: set defaultSender on the connection or sender on the input")
    if sender and is_whatsapp(sender) != is_whatsapp(recipient):
        raise ValueError("sender and recipient must both be whatsapp: addresses or both be phone numbers")
    try:
        input.body.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError("body must be valid UTF-8") from error
    if len(input.body) > 1600:
        raise ValueError("body cannot exceed 1600 characters")
    if not input.body.strip() and not input.media_urls:
        raise ValueError("body or at least one media URL is required")
    if len(input.media_urls) > 10:
        raise ValueError("at most 10 media URLs are allowed")
    form = [("To", recipient)]
    if input.body:
        form.append(("Body", input.body))
    for media_url in input.media_urls:
        if (
            len(media_url.encode("utf-8")) > 2048
            or not media_url
            or any(ord(ch) <= 32 or ord(ch) > 126 for ch in media_url)
        ):
            raise ValueError("media URLs must be printable ASCII without spaces and at most 2048 bytes")
        parsed = urlsplit(media_url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("media URLs must be absolute HTTPS URLs without credentials")
        form.append(("MediaUrl", media_url))
    form.append(("MessagingServiceSid", service) if service else ("From", sender))
    return form, Message(
        account_sid=client.account_sid, messaging_service_sid=service, from_=sender, to=recipient
    )


class SendMessageOperation:
    """Fence one nonrepeatable Twilio Messages POST and classify its outcome."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Twilio client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated send Mutation definition."""
        return SEND_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SendMessageInput) -> IdempotencyKey:
        """Record the Call ID without sending it to Twilio as a replay key."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: SendMessageInput) -> MutationAttempt[Message]:
        """Send under a fence, resending an unknown outcome below the send cap.

        Twilio accepts no idempotency key, so an unknown outcome retries while possible
        sends stay below `call.max_sends` and selects uncertain at the cap. A saved message
        SID is read back instead of resent, and a definite refusal is never resent.
        """
        empty = Message()
        try:
            form, requested = _send_form(self.client, input)
        except ValueError as error:
            return MutationAttempt.branch_result(
                "defect", empty, Receipt(), failure("sendMessage", FailureKind.VALIDATION, str(error))
            )
        try:
            fence = Fence(call, timedelta(seconds=30), max_sends=call.max_sends)
            decision = await fence.decide()
        except ValueError:
            return MutationAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                failure(
                    "sendMessage", FailureKind.LOCAL_DEFECT, "Twilio dispatch fence could not be initialized"
                ),
            )
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                failure(
                    "sendMessage",
                    FailureKind.AVAILABILITY,
                    "Twilio send checkpoint is unreadable; no message was sent in this attempt",
                )
            )
        saved_sid = decision.marker.provider_id if decision.marker else ""
        # A saved SID proves Twilio created the message, so it is read back and never resent.
        if decision.kind == DecisionKind.READ_BACK_REQUIRED or (
            decision.kind == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED and saved_sid
        ):
            return await self._read_back(call, requested, saved_sid)
        # This attempt's send would be the last one the cap allows when no further send remains.
        can_resend_unknown_outcome = decision.prior_send_upper_bound + 1 < call.max_sends
        # An earlier send may have created the message, so a refusal of a resend proves nothing.
        has_possible_earlier_send = decision.prior_send_upper_bound > 0
        authorization, credential_failure, is_transient = await self.client.authorization(call, "sendMessage")
        if credential_failure is not None:
            if has_possible_earlier_send and not is_transient:
                # Terminal credentials forbid the resend, so only the earlier possible send remains.
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        credential_failure.kind,
                        credential_failure.message + "; an earlier attempt may have created the message",
                    ),
                    self.client.receipt(call),
                )
            if has_possible_earlier_send:
                # notSent would hide the earlier possible send, so nothing is recorded.
                return MutationAttempt.retry(credential_failure)
            try:
                await fence.record_not_sent()
            except Exception:
                return MutationAttempt.retry(credential_failure)
            if is_transient:
                return MutationAttempt.retry(credential_failure)
            return MutationAttempt.branch_result("defect", empty, Receipt(), credential_failure)
        assert authorization is not None
        observed_statuses: list[int] = []
        try:
            exchange = await fence.dispatch(
                lambda _: self.client.exchange(
                    authorization,
                    "POST",
                    self.client.messages_url + ".json",
                    form,
                    observed_statuses=observed_statuses,
                )
            )
        except (CheckpointError, InsufficientAttemptTimeError, DispatchNotAllowedError):
            return MutationAttempt.retry(
                failure(
                    "sendMessage",
                    FailureKind.TRANSPORT,
                    "Twilio dispatch checkpoint or attempt time is unavailable",
                )
            )
        except TimeoutError:
            if observed_statuses and 200 <= observed_statuses[-1] < 300:
                # Twilio accepted the message before the write deadline cut its body, so it is never resent.
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        FailureKind.TRANSPORT,
                        "Twilio accepted the message, but its response was interrupted",
                    ),
                    self.client.receipt(call),
                )
            return self._resend_or_select_uncertain(
                call,
                can_resend_unknown_outcome,
                requested,
                None,
                FailureKind.TRANSPORT,
                "Twilio message outcome is unknown",
            )
        if exchange.error == "notBuilt":
            try:
                await fence.record_can_resend()
            except Exception:
                pass  # The request was never sent; a lost checkpoint leaves the claim, which still counts.
            if has_possible_earlier_send:
                # The same input cannot build a request later, so only the earlier possible send remains.
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        FailureKind.LOCAL_DEFECT,
                        "Twilio request could not be built; an earlier attempt may have created the message",
                    ),
                    self.client.receipt(call),
                )
            return MutationAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                failure("sendMessage", FailureKind.LOCAL_DEFECT, "Twilio request could not be built"),
            )
        if exchange.error:
            if exchange.error == "beforeSend":
                try:
                    await fence.record_can_resend()
                except Exception:
                    return MutationAttempt.retry(
                        failure(
                            "sendMessage",
                            FailureKind.TRANSPORT,
                            "Twilio could not be reached and its dispatch checkpoint is unavailable",
                        )
                    )
                return MutationAttempt.retry(
                    failure(
                        "sendMessage",
                        FailureKind.TRANSPORT,
                        "Twilio could not be reached, so no message was sent",
                    )
                )
            return self._resend_or_select_uncertain(
                call,
                can_resend_unknown_outcome,
                requested,
                None,
                FailureKind.TRANSPORT,
                "Twilio message outcome is unknown",
            )
        receipt = self.client.receipt(call, exchange)
        status = exchange.status
        is_body_unreadable = exchange.is_body_too_large or exchange.has_body_read_failed
        if 200 <= status < 300:
            # Twilio created the message, so an unusable body selects uncertain and is never resent.
            if exchange.is_body_too_large:
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Twilio accepted the message, but its response exceeds the configured size limit",
                    ),
                    receipt,
                )
            if exchange.has_body_read_failed:
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        FailureKind.TRANSPORT,
                        "Twilio accepted the message, but its response was interrupted",
                    ),
                    receipt,
                )
            try:
                message = self.client.decode_message(exchange.body, authorization)
            except ValueError:
                accepted_sid = _message_sid(exchange.body)
                if _MESSAGE.fullmatch(accepted_sid):
                    # The SID names the created message, so it is read back and never resent.
                    return await self._read_back_named_message(
                        call, fence, requested, exchange, accepted_sid, authorization
                    )
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        FailureKind.PROTOCOL,
                        "Twilio accepted the message, but its response is malformed",
                    ),
                    receipt,
                )
            try:
                await fence.record_provider_id(message.sid)
            except Exception:
                # The accepted response remains definitive when the recovery checkpoint fails.
                pass
            return MutationAttempt.branch_result(
                "accepted", message, self.client.receipt(call, exchange, message.sid)
            )
        if not is_body_unreadable and _MESSAGE.fullmatch(_message_sid(exchange.body)):
            # An error status naming a created message is contradictory, so its SID is read back.
            return await self._read_back_named_message(
                call, fence, requested, exchange, _message_sid(exchange.body), authorization
            )
        if status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                suffix = (
                    " before creating it; retry checkpoint is unavailable"
                    if status == 429
                    else " and retry checkpoint are temporarily unavailable"
                )
                text = (
                    "Twilio rate limited the message" + suffix if status == 429 else "Twilio service" + suffix
                )
                return MutationAttempt.retry(
                    failure(
                        "sendMessage",
                        FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                        text,
                    ),
                    self.client.retry_after(exchange),
                )
            if status == 429:
                return MutationAttempt.retry(
                    failure(
                        "sendMessage",
                        FailureKind.RATE_LIMIT,
                        "Twilio rate limited the message before creating it",
                    ),
                    self.client.retry_after(exchange),
                )
            return MutationAttempt.retry(
                failure("sendMessage", FailureKind.AVAILABILITY, "Twilio service is temporarily unavailable"),
                self.client.retry_after(exchange),
            )
        # An unreadable error body cannot prove a refusal, including a 401 credential rejection.
        if status in _DEFINITE_REFUSAL_STATUSES and not is_body_unreadable:
            code = error_code(exchange.body)
            rejected = replace(requested, error_code=code)
            refusal = rejection("sendMessage", "message", status, code)
            if status == 401:
                (
                    replacement,
                    refresh_failure,
                    is_refresh_failure_transient,
                ) = await self.client.authorization_after_rejection(call)
                # A readable 401 proves Twilio created nothing, so a new credential or a transient
                # refresh failure lets the next attempt send again.
                if (refresh_failure is not None and is_refresh_failure_transient) or (
                    replacement is not None and replacement != authorization
                ):
                    try:
                        await fence.record_can_resend()
                    except Exception:
                        return MutationAttempt.retry(
                            failure(
                                "sendMessage",
                                FailureKind.AVAILABILITY,
                                "Twilio credential refresh and retry checkpoint are temporarily unavailable",
                            )
                        )
                    return MutationAttempt.retry(
                        refresh_failure
                        or failure(
                            "sendMessage",
                            FailureKind.AUTHENTICATION,
                            "Twilio credential changed after its rejection",
                        )
                    )
                refusal = refresh_failure or failure(
                    "sendMessage",
                    FailureKind.AUTHENTICATION,
                    "Twilio rejected the message credentials; update the connection",
                )
            rejection_receipt = self.client.receipt(call, exchange, error_code=code)
            if has_possible_earlier_send:
                return MutationAttempt.uncertain(rejected, refusal, rejection_receipt)
            try:
                await fence.record_can_resend()
            except Exception:
                pass  # The branch is terminal, so a lost canResend checkpoint cannot cause a resend.
            return MutationAttempt.branch_result("providerRejected", rejected, rejection_receipt, refusal)
        return self._resend_or_select_uncertain(
            call,
            can_resend_unknown_outcome,
            requested,
            exchange,
            FailureKind.AVAILABILITY,
            "Twilio message outcome is unknown",
        )

    def _resend_or_select_uncertain(
        self,
        call: Call,
        can_resend_unknown_outcome: bool,
        requested: Message,
        exchange: Exchange | None,
        kind: FailureKind,
        message: str,
    ) -> MutationAttempt[Message]:
        """Retry a possibly sent message while the send cap allows another send."""
        unknown = failure("sendMessage", kind, message)
        if can_resend_unknown_outcome:
            # The claim stays the last marker, so the next attempt counts this send.
            return MutationAttempt.retry(unknown, self.client.retry_after(exchange) if exchange else 0)
        receipt = self.client.receipt(call, exchange) if exchange else self.client.receipt(call)
        return MutationAttempt.uncertain(requested, unknown, receipt)

    async def _read_back_named_message(
        self,
        call: Call,
        fence: Fence,
        requested: Message,
        exchange: Exchange,
        message_sid: str,
        authorization: tuple[str, str],
    ) -> MutationAttempt[Message]:
        """Checkpoint a SID that a send response named and read that message back.

        A SID that contains the credential is never checkpointed, read back, or put in a Receipt.
        Read-back still runs when the checkpoint fails, but a transient failure cannot retry then.
        """
        if authorization[1] and authorization[1] in message_sid:
            return MutationAttempt.uncertain(
                requested,
                failure(
                    "sendMessage",
                    FailureKind.PROTOCOL,
                    "Twilio accepted the request but returned an unusable message",
                ),
                self.client.receipt(call, exchange),
            )
        is_provider_id_saved = True
        try:
            await fence.record_provider_id(message_sid)
        except Exception:
            is_provider_id_saved = False
        return await self._read_back(call, requested, message_sid, is_provider_id_saved)

    async def _read_back(
        self, call: Call, requested: Message, provider_id: str, is_provider_id_saved: bool = True
    ) -> MutationAttempt[Message]:
        """Confirm a created message by SID; a transient failure retries only with the SID saved."""
        if not _MESSAGE.fullmatch(provider_id):
            return MutationAttempt.uncertain(
                requested,
                failure("sendMessage", FailureKind.TRANSPORT, "Twilio send outcome cannot be confirmed"),
                self.client.receipt(call),
            )
        authorization, credential_failure, is_transient = await self.client.authorization(call, "sendMessage")
        if credential_failure is not None:
            if is_transient and is_provider_id_saved:
                return MutationAttempt.retry(credential_failure)
            if is_transient:
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        credential_failure.kind,
                        credential_failure.message
                        + "; Twilio created the message, but its SID could not be saved for read-back",
                    ),
                    self.client.receipt(call, message_sid=provider_id),
                )
            return MutationAttempt.uncertain(
                requested,
                failure(
                    "sendMessage",
                    FailureKind.AUTHENTICATION,
                    "Twilio accepted message cannot be read; reconnect the connection",
                ),
                self.client.receipt(call, message_sid=provider_id),
            )
        assert authorization is not None
        exchange = await self.client.exchange(
            authorization, "GET", self.client.messages_url + "/" + provider_id + ".json"
        )
        if (
            exchange.error
            or exchange.has_body_read_failed
            or exchange.status in (408, 429)
            or exchange.status >= 500
        ):
            if not is_provider_id_saved:
                return MutationAttempt.uncertain(
                    requested,
                    failure(
                        "sendMessage",
                        FailureKind.AVAILABILITY,
                        "Twilio created the message, but its read-back is unavailable "
                        "and its SID could not be saved",
                    ),
                    self.client.receipt(call, exchange, provider_id),
                )
            return MutationAttempt.retry(
                failure(
                    "sendMessage",
                    FailureKind.AVAILABILITY,
                    "Twilio accepted message read-back is temporarily unavailable",
                )
            )
        receipt = self.client.receipt(call, exchange, provider_id)
        if exchange.status != 200 or exchange.is_body_too_large:
            return MutationAttempt.uncertain(
                requested,
                failure(
                    "sendMessage", FailureKind.PROTOCOL, "Twilio accepted message could not be confirmed"
                ),
                receipt,
            )
        try:
            message = self.client.decode_message(exchange.body, authorization)
            if message.sid != provider_id or message.to != requested.to:
                raise ValueError("message identity differs")
        except ValueError:
            return MutationAttempt.uncertain(
                requested,
                failure(
                    "sendMessage", FailureKind.PROTOCOL, "Twilio accepted message could not be confirmed"
                ),
                receipt,
            )
        return MutationAttempt.branch_result("accepted", message, receipt)


class GetMessageOperation:
    """Read a Twilio Message by its stable SID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Twilio client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated message Query definition."""
        return GET_MESSAGE_DEFINITION

    async def invoke(self, call: Call, input: GetMessageInput) -> QueryAttempt[Message]:
        """Classify message reads, including transient provider and transport failures."""
        empty = Message()
        sid = input.message_sid.strip()
        if not _MESSAGE.fullmatch(sid):
            return QueryAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                failure(
                    "getMessage",
                    FailureKind.VALIDATION,
                    "message SID must be SM or MM followed by 32 lowercase hexadecimal characters",
                ),
            )
        authorization, credential_failure, is_transient = await self.client.authorization(call, "getMessage")
        if credential_failure is not None:
            if is_transient:
                return QueryAttempt.retry(credential_failure)
            return QueryAttempt.branch_result("defect", empty, Receipt(), credential_failure)
        assert authorization is not None
        exchange = await self.client.exchange(
            authorization, "GET", self.client.messages_url + "/" + sid + ".json"
        )
        if exchange.error == "notBuilt":
            return QueryAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                failure("getMessage", FailureKind.LOCAL_DEFECT, "Twilio request could not be built"),
            )
        if exchange.error:
            return QueryAttempt.retry(
                failure(
                    "getMessage", FailureKind.TRANSPORT, "Twilio message status is temporarily unavailable"
                )
            )
        receipt = self.client.receipt(call, exchange, sid)
        status = exchange.status
        if 200 <= status < 300:
            if exchange.has_body_read_failed:
                return QueryAttempt.retry(
                    failure("getMessage", FailureKind.TRANSPORT, "Twilio message response was interrupted")
                )
            if exchange.is_body_too_large:
                return QueryAttempt.branch_result(
                    "invalidResponse",
                    empty,
                    receipt,
                    failure(
                        "getMessage",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Twilio message response exceeds the configured size limit",
                    ),
                )
            try:
                message = self.client.decode_message(exchange.body, authorization)
                if message.sid != sid:
                    raise ValueError("message SID differs")
            except ValueError:
                return QueryAttempt.branch_result(
                    "invalidResponse",
                    empty,
                    receipt,
                    failure("getMessage", FailureKind.PROTOCOL, "Twilio returned an invalid message"),
                )
            return QueryAttempt.branch_result("found", message, receipt)
        if status == 404:
            code = error_code(exchange.body)
            return QueryAttempt.branch_result(
                "notFound",
                empty,
                self.client.receipt(call, exchange, sid, code),
                failure("getMessage", FailureKind.NOT_FOUND, "Twilio has no message with that SID"),
            )
        if status == 429:
            return QueryAttempt.retry(
                failure("getMessage", FailureKind.RATE_LIMIT, "Twilio rate limited the message query"),
                self.client.retry_after(exchange),
            )
        if status == 408 or status >= 500:
            return QueryAttempt.retry(
                failure(
                    "getMessage", FailureKind.AVAILABILITY, "Twilio message status is temporarily unavailable"
                )
            )
        if 400 <= status < 500:
            code = error_code(exchange.body)
            return QueryAttempt.branch_result(
                "providerRejected",
                empty,
                self.client.receipt(call, exchange, sid, code),
                rejection("getMessage", "message query", status, code),
            )
        return QueryAttempt.branch_result(
            "invalidResponse",
            empty,
            receipt,
            failure("getMessage", FailureKind.PROTOCOL, "Twilio returned an unexpected HTTP status"),
        )


class ListMessagesOperation:
    """Read one page of account-scoped message metadata."""

    def __init__(self, client: Client) -> None:
        """Bind the Twilio Messages client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated message list contract."""
        return LIST_MESSAGES_DEFINITION

    async def invoke(self, call: Call, input: ListMessagesInput) -> QueryAttempt[MessagePage]:
        """Validate the filters and project each message without its body."""
        operation = "listMessages"
        empty = MessagePage()
        if (
            not _is_page_integer(input.page)
            or not _is_page_integer(input.page_size)
            or input.page_size > 1000
            or any(
                value and (not value.isascii() or not safe_address(value))
                for value in (input.to, input.from_)
            )
        ):
            return QueryAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                failure(
                    operation, FailureKind.VALIDATION, "message list filters or page settings are invalid"
                ),
            )
        authorization, issue, is_transient = await self.client.authorization(call, operation)
        if issue is not None:
            return (
                QueryAttempt.retry(issue)
                if is_transient
                else QueryAttempt.branch_result("defect", empty, Receipt(), issue)
            )
        assert authorization is not None
        fields = (
            ("From", input.from_),
            ("Page", input.page),
            ("PageSize", input.page_size),
            ("To", input.to),
        )
        query = urlencode([(key, str(value)) for key, value in fields if value])
        target = self.client.messages_url + ".json" + ("?" + query if query else "")
        exchange = await self.client.exchange(authorization, "GET", target)
        if exchange.error == "notBuilt":
            return QueryAttempt.branch_result(
                "defect",
                empty,
                Receipt(),
                failure(operation, FailureKind.LOCAL_DEFECT, "message list request could not be built"),
            )
        if exchange.error:
            return QueryAttempt.retry(
                failure(operation, FailureKind.TRANSPORT, "Twilio message list is temporarily unavailable")
            )
        if exchange.status == 429:
            return QueryAttempt.retry(
                failure(operation, FailureKind.RATE_LIMIT, "Twilio rate limited the message list"),
                self.client.retry_after(exchange),
            )
        if exchange.status == 408 or exchange.status >= 500:
            return QueryAttempt.retry(
                failure(operation, FailureKind.AVAILABILITY, "Twilio message list is temporarily unavailable")
            )
        if exchange.status != 200:
            code = error_code(exchange.body)
            return QueryAttempt.branch_result(
                "providerRejected",
                empty,
                self.client.receipt(call, exchange, error_code=code),
                rejection(operation, "message list", exchange.status, code),
            )
        if exchange.has_body_read_failed:
            return QueryAttempt.retry(
                failure(operation, FailureKind.TRANSPORT, "Twilio message list response was interrupted")
            )
        receipt = self.client.receipt(call, exchange)
        if exchange.is_body_too_large:
            return QueryAttempt.branch_result(
                "invalidResponse",
                empty,
                receipt,
                failure(
                    operation,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Twilio message list exceeds the configured size limit",
                ),
            )
        try:
            document = json.loads(exchange.body, parse_constant=reject_invalid_json_constant)
            if not isinstance(document, dict) or not isinstance(document.get("messages"), list):
                raise ValueError("message list is missing")
            page = document.get("page")
            page_size = document.get("page_size")
            page = 0 if page is None else page
            page_size = 0 if page_size is None else page_size
            if not _is_page_integer(page) or not _is_page_integer(page_size):
                raise ValueError("message list pagination is invalid")
            messages = tuple(
                self.client.convert_message_resource(item, authorization) for item in document["messages"]
            )
        except ValueError:
            return QueryAttempt.branch_result(
                "invalidResponse",
                empty,
                receipt,
                failure(operation, FailureKind.PROTOCOL, "Twilio returned an invalid message list"),
            )
        return QueryAttempt.branch_result("listed", MessagePage(messages, page, page_size), receipt)


class DeleteMessageOperation:
    """Delete one stored message and accept a verified absence."""

    def __init__(self, client: Client) -> None:
        """Bind the Twilio Messages client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated message deletion contract."""
        return DELETE_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, _: DeleteMessageInput) -> IdempotencyKey:
        """Correlate repeat-safe deletion attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteMessageInput) -> MutationAttempt[DeletedMessage]:
        """Delete the requested SID and verify the outcome."""
        operation: Literal["deleteMessage"] = "deleteMessage"
        empty = DeletedMessage()
        result = await _message_write(self.client, call, operation, input.message_sid, empty)
        if isinstance(result, MutationAttempt):
            return result
        exchange, _, sid = result
        is_definite_refusal = _is_definite_message_refusal(exchange)
        is_empty_confirmation = (
            exchange.status == 204
            and not exchange.has_body_read_failed
            and not exchange.is_body_too_large
            and not exchange.body
        )
        if is_empty_confirmation or (exchange.status == 404 and is_definite_refusal):
            return MutationAttempt.branch_result(
                "deleted", DeletedMessage(sid), self.client.receipt(call, exchange, sid)
            )
        if is_definite_refusal:
            code = error_code(exchange.body)
            return MutationAttempt.branch_result(
                "providerRejected",
                empty,
                self.client.receipt(call, exchange, sid, code),
                rejection(operation, "message deletion", exchange.status, code),
            )
        return MutationAttempt.retry(
            failure(operation, FailureKind.AVAILABILITY, "Twilio message deletion outcome is unknown")
        )


class RedactMessageOperation:
    """Replace a stored message body with empty text."""

    def __init__(self, client: Client) -> None:
        """Bind the Twilio Messages client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated message redaction contract."""
        return REDACT_MESSAGE_DEFINITION

    def idempotency_key(self, call_id: CallID, _: RedactMessageInput) -> IdempotencyKey:
        """Correlate repeat-safe redaction attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: RedactMessageInput) -> MutationAttempt[Message]:
        """Submit an empty body and validate the response identity."""
        operation: Literal["redactMessage"] = "redactMessage"
        empty = Message()
        result = await _message_write(self.client, call, operation, input.message_sid, empty)
        if isinstance(result, MutationAttempt):
            return result
        exchange, authorization, sid = result
        if exchange.status != 200:
            if not _is_definite_message_refusal(exchange):
                return MutationAttempt.retry(
                    failure(
                        operation, FailureKind.AVAILABILITY, "Twilio message redaction outcome is unknown"
                    )
                )
            if exchange.status == 404:
                return MutationAttempt.branch_result(
                    "notFound",
                    empty,
                    self.client.receipt(call, exchange, sid),
                    failure(operation, FailureKind.NOT_FOUND, "Twilio has no message with that SID"),
                )
            code = error_code(exchange.body)
            return MutationAttempt.branch_result(
                "providerRejected",
                empty,
                self.client.receipt(call, exchange, sid, code),
                rejection(operation, "message redaction", exchange.status, code),
            )
        if exchange.has_body_read_failed or exchange.is_body_too_large:
            return MutationAttempt.retry(
                failure(operation, FailureKind.TRANSPORT, "Twilio message redaction response was interrupted")
            )
        try:
            message = self.client.decode_message(exchange.body, authorization)
            if message.sid != sid:
                raise ValueError("message SID differs")
        except ValueError:
            return MutationAttempt.retry(
                failure(operation, FailureKind.PROTOCOL, "Twilio message redaction response was invalid")
            )
        return MutationAttempt.branch_result("redacted", message, self.client.receipt(call, exchange, sid))


MessageOutput = TypeVar("MessageOutput")


async def _message_write(
    client: Client,
    call: Call,
    operation: Literal["deleteMessage", "redactMessage"],
    message_sid: str,
    empty: MessageOutput,
) -> MutationAttempt[MessageOutput] | tuple[Exchange, tuple[str, str], str]:
    sid = message_sid.strip()
    if not _MESSAGE.fullmatch(sid):
        return MutationAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            failure(
                operation,
                FailureKind.VALIDATION,
                "message SID must be SM or MM followed by 32 lowercase hexadecimal characters",
            ),
        )
    authorization, issue, is_transient = await client.authorization(call, operation)
    if issue is not None:
        return (
            MutationAttempt.retry(issue)
            if is_transient
            else MutationAttempt.branch_result("defect", empty, Receipt(), issue)
        )
    assert authorization is not None
    is_delete = operation == "deleteMessage"
    action = "deletion" if is_delete else "redaction"
    method = "DELETE" if is_delete else "POST"
    form = None if is_delete else [("Body", "")]
    exchange = await client.exchange(authorization, method, f"{client.messages_url}/{sid}.json", form=form)
    if exchange.error == "notBuilt":
        return MutationAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            failure(operation, FailureKind.LOCAL_DEFECT, f"message {action} request could not be built"),
        )
    if exchange.error:
        return MutationAttempt.retry(
            failure(operation, FailureKind.TRANSPORT, f"Twilio message {action} is temporarily unavailable")
        )
    if exchange.status == 429:
        return MutationAttempt.retry(
            failure(operation, FailureKind.RATE_LIMIT, f"Twilio rate limited message {action}"),
            client.retry_after(exchange),
        )
    if exchange.status == 408 or exchange.status >= 500:
        return MutationAttempt.retry(
            failure(
                operation, FailureKind.AVAILABILITY, f"Twilio message {action} is temporarily unavailable"
            )
        )
    return exchange, authorization, sid


def _is_definite_message_refusal(exchange: Exchange) -> bool:
    if (
        exchange.is_body_too_large
        or exchange.has_body_read_failed
        or exchange.status not in _DEFINITE_REFUSAL_STATUSES
    ):
        return False
    try:
        value = json.loads(exchange.body, parse_constant=reject_invalid_json_constant)
    except ValueError:
        return False
    return isinstance(value, dict) and set(value) == {"code"} and error_code(exchange.body) in (20003, 20404)


def _is_page_integer(value: object) -> bool:
    return type(value) is int and 0 <= value <= (1 << 63) - 1
