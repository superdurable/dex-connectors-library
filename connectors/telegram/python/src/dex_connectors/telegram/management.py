# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Telegram message, chat, callback, file, and media operations."""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any, Generic, TypeVar
from urllib.parse import urlencode, urlsplit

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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as defs
from ._generated import models
from .client import _DEFINITE_REFUSAL_STATUSES, Client, Exchange, _failure, _rejection_kind, _valid_chat_id

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Document = dict[str, Any]
_FORM_HEADERS = {"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"}
_NOT_FOUND_DETAILS = ("not found", "participant", "wrong file identifier")
_MEMBER_STATUSES = frozenset(("creator", "administrator", "member", "restricted", "left", "kicked"))
_CHAT_ACTIONS = frozenset(
    (
        "typing",
        "upload_photo",
        "record_video",
        "upload_video",
        "record_voice",
        "upload_voice",
        "upload_document",
        "choose_sticker",
        "find_location",
        "record_video_note",
        "upload_video_note",
    )
)


@dataclass(frozen=True, slots=True)
class _Envelope:
    ok: bool
    result: Any
    has_result: bool
    error_code: int
    description: str


class _Operation(Generic[_Input, _Output]):
    operation: str
    empty: Callable[[], _Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Telegram client is required")
        self.client = client

    async def _request(self, token: str, method: str, parameters: dict[str, str]) -> Exchange:
        endpoint = f"{self.client.base_url}/bot{token}/{self.operation}"
        data = urlencode(sorted(parameters.items())).encode()
        try:
            if method == "GET":
                request = self.client.http_client.build_request(
                    "GET", endpoint + "?" + data.decode(), headers={"Accept": "application/json"}
                )
            else:
                request = self.client.http_client.build_request(
                    "POST", endpoint, content=data, headers=_FORM_HEADERS
                )
        except (ValueError, UnicodeError):
            return Exchange(error="request")
        return await self.client.request(request)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self.contract

    def _failure(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            branch, self.empty(), Receipt(), _failure(self.operation, kind, message)
        )

    def _defect(self) -> QueryAttempt[_Output]:
        return self._failure("defect", FailureKind.VALIDATION, "Bot API lookup input invalid")

    async def _read(
        self,
        call: Call,
        parameters: dict[str, str],
        decode: Callable[[Any], _Output],
        has_not_found: bool = False,
    ) -> QueryAttempt[_Output]:
        token = await self.client.resolve_bot_token(call)
        if not token:
            return self._failure("defect", FailureKind.AUTHENTICATION, "bot token unavailable")
        response = await self._request(token, "GET", parameters)
        problem = _retry_problem(self.operation, response)
        if problem is not None:
            return QueryAttempt.retry(problem, response.retry_after)
        if response.error == "too_large":
            return self._failure(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Bot API response exceeded limit"
            )
        try:
            envelope = _decode_envelope(response.body)
            if not envelope.ok:
                if (
                    has_not_found
                    and response.status == 400
                    and any(detail in envelope.description.lower() for detail in _NOT_FOUND_DETAILS)
                ):
                    return self._failure("notFound", FailureKind.NOT_FOUND, "Telegram resource not found")
                return self._failure(
                    "providerRejected", _rejection_kind(response.status), "Telegram rejected lookup"
                )
            if response.status != 200:
                raise ValueError("Bot API status inconsistent")
            return QueryAttempt.branch_result("found", decode(envelope.result), Receipt())
        except (ValueError, TypeError, RecursionError):
            return self._failure("invalidResponse", FailureKind.PROTOCOL, "Bot API response invalid")


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Correlate retries without a Telegram idempotency header."""
        return IdempotencyKey(call_id)

    def _failure(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(
            branch, self.empty(), Receipt(), _failure(self.operation, kind, message)
        )

    def _defect(self) -> MutationAttempt[_Output]:
        return self._failure("defect", FailureKind.VALIDATION, "Bot API action input invalid")

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(_failure(self.operation, kind, message), delay)

    async def _action(
        self,
        call: Call,
        parameters: dict[str, str],
        branch: str,
        result: _Output,
        is_confirmed: Callable[[Any], bool],
        already_done: str = "",
    ) -> MutationAttempt[_Output]:
        token = await self.client.resolve_bot_token(call)
        if not token:
            return self._failure("defect", FailureKind.AUTHENTICATION, "bot token unavailable")
        response = await self._request(token, "POST", parameters)
        problem = _retry_problem(self.operation, response)
        if problem is not None:
            return MutationAttempt.retry(problem, response.retry_after)
        if response.error == "too_large":
            return self._retry(FailureKind.RESPONSE_TOO_LARGE, "Bot API response exceeded limit")
        try:
            envelope = _decode_envelope(response.body)
            if not envelope.ok:
                if already_done and response.status == 400 and already_done in envelope.description.lower():
                    return MutationAttempt.branch_result(branch, result, Receipt())
                if _definite_refusal(response.status, envelope):
                    return self._failure(
                        "providerRejected", _rejection_kind(response.status), "Telegram rejected action"
                    )
                return self._retry(FailureKind.AVAILABILITY, "Telegram action outcome unknown")
            if response.status != 200 or not is_confirmed(envelope.result):
                raise ValueError("Telegram did not confirm the action")
            return MutationAttempt.branch_result(branch, result, Receipt())
        except (ValueError, TypeError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Bot API confirmation invalid")


class _Limited(_Mutation[_Input, _Output]):
    async def _send(
        self,
        call: Call,
        form: dict[str, str],
        decode: Callable[[Any], tuple[_Output, str]],
    ) -> MutationAttempt[_Output]:
        token = await self.client.resolve_bot_token(call)
        if not token:
            return self._failure("defect", FailureKind.AUTHENTICATION, "bot token unavailable")
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._failure(
                "defect", FailureKind.LOCAL_DEFECT, "Telegram dispatch checkpoint unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "Telegram dispatch checkpoint unavailable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._uncertain(FailureKind.AVAILABILITY, "Telegram send could not be confirmed")
        prior = decision.prior_send_upper_bound or 0
        can_resend_unknown = prior + 1 < call.max_sends

        async def send(_: datetime) -> Exchange:
            return await self._request(token, "POST", form)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.TRANSPORT, "Telegram dispatch was not started")
        if response.status in (429, 503):
            return await self._retry_refusal(fence, response.status == 429, response.retry_after)
        if response.error and not response.request_sent and await _record_resend(fence):
            return self._retry(FailureKind.TRANSPORT, "Telegram was unreachable before send")
        delay = response.header_retry_after
        if response.error:
            return self._unknown(can_resend_unknown, FailureKind.TRANSPORT, delay)
        if response.status == 408 or response.status >= 500:
            return self._unknown(can_resend_unknown, FailureKind.AVAILABILITY, delay)
        try:
            envelope = _decode_envelope(response.body)
        except (ValueError, TypeError, RecursionError):
            kind = FailureKind.AVAILABILITY if response.status >= 400 else FailureKind.PROTOCOL
            return self._unknown(can_resend_unknown, kind, delay)
        rejection = (
            response.status if response.status >= 400 else envelope.error_code if not envelope.ok else 0
        )
        if rejection:
            if response.status < 400 and rejection in (429, 503):
                return await self._retry_refusal(fence, True, delay)
            if (
                not prior
                and 400 <= rejection < 500
                and not envelope.ok
                and _definite_refusal(rejection, envelope)
            ):
                await _record_resend(fence)
                return self._failure(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "Telegram rejected the send"
                )
            kind = FailureKind.AVAILABILITY if rejection >= 400 else FailureKind.PROTOCOL
            return self._unknown(can_resend_unknown, kind, delay)
        if not envelope.ok or response.status != 200:
            return self._unknown(can_resend_unknown, FailureKind.PROTOCOL, delay)
        try:
            result, provider_id = decode(envelope.result)
        except (ValueError, TypeError, RecursionError):
            return self._unknown(can_resend_unknown, FailureKind.PROTOCOL, delay)
        try:
            await fence.record_provider_id(provider_id)
        except (CheckpointError, DispatchNotAllowedError):
            return self._failure(
                "defect", FailureKind.LOCAL_DEFECT, "Telegram confirmation checkpoint unavailable"
            )
        return MutationAttempt.branch_result("sent", result, Receipt())

    async def _retry_refusal(
        self, fence: Fence, is_rate_limit: bool, delay: float
    ) -> MutationAttempt[_Output]:
        if not await _record_resend(fence):
            return self._retry(FailureKind.AVAILABILITY, "retry checkpoint unavailable")
        kind = FailureKind.RATE_LIMIT if is_rate_limit else FailureKind.AVAILABILITY
        return self._retry(kind, "Telegram did not process the send", delay)

    def _unknown(self, can_retry: bool, kind: FailureKind, delay: float) -> MutationAttempt[_Output]:
        message = "Telegram send outcome unknown"
        return self._retry(kind, message, delay) if can_retry else self._uncertain(kind, message)

    def _uncertain(self, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(self.empty(), _failure(self.operation, kind, message), Receipt())


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _retry_problem(operation: str, response: Exchange) -> Failure | None:
    if response.status == 429:
        return _failure(operation, FailureKind.RATE_LIMIT, "Telegram rate limited the request")
    if response.status == 408 or response.status >= 500:
        return _failure(operation, FailureKind.AVAILABILITY, "Telegram is unavailable")
    if response.error in ("request", "read"):
        return _failure(operation, FailureKind.TRANSPORT, "Bot API request failed")
    return None


def _decode_envelope(body: bytes) -> _Envelope:
    row = _record(json.loads(body, parse_constant=_invalid_json_constant))
    ok = row.get("ok")
    if ok is not None and type(ok) is not bool:
        raise ValueError("Bot API ok flag invalid")
    if ok and "result" not in row:
        raise ValueError("Bot API result missing")
    return _Envelope(
        ok is True,
        row.get("result"),
        "result" in row,
        _integer(row.get("error_code")),
        _string(row.get("description")),
    )


def _definite_refusal(status: int, envelope: _Envelope) -> bool:
    return (
        status in _DEFINITE_REFUSAL_STATUSES
        and envelope.error_code == status
        and bool(envelope.description)
        and not envelope.has_result
    )


def _record(value: Any) -> _Document:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("Bot API object invalid")
    return value


def _string(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Bot API string invalid")
    return value


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("Bot API integer invalid")
    return value


def _positive(value: int) -> bool:
    return _integer(value) > 0


def _confirmed(value: Any) -> bool:
    return value is True


def _member(value: Any) -> models.ChatMemberSummary:
    member = _record(value)
    identity = _integer(_record(member.get("user")).get("id"))
    status = _string(member.get("status"))
    if identity <= 0 or status not in _MEMBER_STATUSES:
        raise ValueError("Bot API member identity invalid")
    return models.ChatMemberSummary(identity, status)


def _administrators(value: Any) -> models.ChatAdministrators:
    if not isinstance(value, list):
        raise ValueError("Bot API administrator list invalid")
    members = tuple(_member(entry) for entry in value)
    if any(member.status not in ("creator", "administrator") for member in members):
        raise ValueError("Bot API administrator status invalid")
    return models.ChatAdministrators(members)


def _file(value: Any) -> models.TelegramFile:
    row = _record(value)
    identity, unique_id = _string(row.get("file_id")), _string(row.get("file_unique_id"))
    size, path = _integer(row.get("file_size")), _string(row.get("file_path"))
    if (
        not identity
        or not unique_id
        or size < 0
        or path.startswith("/")
        or any(marker in path for marker in ("..", "://", "?"))
    ):
        raise ValueError("Bot API file metadata invalid")
    return models.TelegramFile(identity, unique_id, size, path)


def _sent(value: Any) -> tuple[models.SentMessage, str]:
    row = _record(value)
    message_id, date = _integer(row.get("message_id")), _integer(row.get("date"))
    chat_id = _integer(_record(row.get("chat")).get("id"))
    if message_id <= 0 or date <= 0 or chat_id == 0:
        raise ValueError("Bot API message identity invalid")
    return models.SentMessage(chat_id, message_id, date), str(message_id)


def _album(value: Any) -> tuple[models.SentMessages, str]:
    if not isinstance(value, list) or not 2 <= len(value) <= 10:
        raise ValueError("Bot API album invalid")
    messages = tuple(_sent(item)[0] for item in value)
    return models.SentMessages(messages), str(messages[0].message_id)


def _valid_text(value: str, limit: int) -> bool:
    return len(value) <= limit and not any(0xD800 <= ord(character) <= 0xDFFF for character in value)


def _identifier(value: str) -> bool:
    return _valid_text(value, 512) and bool(value.strip()) and len(value.encode()) <= 512


def _media(value: str) -> bool:
    if not _valid_text(value, 1024) or not value or value.strip() != value or len(value.encode()) > 1024:
        return False
    if value.startswith("https://"):
        try:
            parsed = urlsplit(value)
            return (
                bool(parsed.netloc) and parsed.username is None and not parsed.query and not parsed.fragment
            )
        except ValueError:
            return False
    return "://" not in value and not any(character in value for character in " \t\r\n")


def _coordinate(value: float) -> str:
    decimal = format(Decimal(str(value)), "f")
    return decimal.rstrip("0").rstrip(".") if "." in decimal else decimal


def _media_group_json(items: tuple[models.MediaGroupItem, ...]) -> str:
    body = json.dumps(
        [
            {"type": item.type, "media": item.media, **({"caption": item.caption} if item.caption else {})}
            for item in items
        ],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return body.translate(
        {
            ord("<"): "\\u003c",
            ord(">"): "\\u003e",
            ord("&"): "\\u0026",
            0x2028: "\\u2028",
            0x2029: "\\u2029",
        }
    )


def _inline_results(value: str) -> bool:
    if not _valid_text(value, 1 << 20) or len(value.encode()) > 1 << 20:
        return False
    try:
        records = json.loads(value, parse_constant=_invalid_json_constant)
    except (ValueError, RecursionError):
        return False
    return isinstance(records, list) and len(records) <= 50


def _invalid_json_constant(value: str) -> None:
    raise ValueError("non-finite JSON number")


class EditMessageTextOperation(_Mutation[models.EditMessageTextInput, models.MessageActionResult]):
    """Replace the plain text of a bot-editable chat message."""

    operation = "editMessageText"
    contract = defs.EDIT_MESSAGE_TEXT_DEFINITION
    empty = models.MessageActionResult

    async def invoke(
        self, call: Call, input: models.EditMessageTextInput
    ) -> MutationAttempt[models.MessageActionResult]:
        """Execute the edit message text operation inside a Dex Step."""
        if (
            not _valid_chat_id(input.chat_id)
            or not _positive(input.message_id)
            or not input.text.strip()
            or not _valid_text(input.text, 4096)
        ):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "message_id": str(input.message_id), "text": input.text}
        return await self._action(
            call,
            parameters,
            "edited",
            models.MessageActionResult(input.chat_id, input.message_id),
            lambda value: _integer(_record(value).get("message_id")) == input.message_id,
            "message is not modified",
        )


class DeleteMessageOperation(_Mutation[models.MessageReferenceInput, models.MessageActionResult]):
    """Delete a chat message within Telegram's deletion limits."""

    operation = "deleteMessage"
    contract = defs.DELETE_MESSAGE_DEFINITION
    empty = models.MessageActionResult

    async def invoke(
        self, call: Call, input: models.MessageReferenceInput
    ) -> MutationAttempt[models.MessageActionResult]:
        """Execute the delete message operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or not _positive(input.message_id):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "message_id": str(input.message_id)}
        return await self._action(
            call,
            parameters,
            "deleted",
            models.MessageActionResult(input.chat_id, input.message_id),
            _confirmed,
            "message to delete not found",
        )


class PinChatMessageOperation(_Mutation[models.MessageReferenceInput, models.MessageActionResult]):
    """Add a message to the chat's pinned messages."""

    operation = "pinChatMessage"
    contract = defs.PIN_CHAT_MESSAGE_DEFINITION
    empty = models.MessageActionResult

    async def invoke(
        self, call: Call, input: models.MessageReferenceInput
    ) -> MutationAttempt[models.MessageActionResult]:
        """Execute the pin chat message operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or not _positive(input.message_id):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "message_id": str(input.message_id)}
        return await self._action(
            call,
            parameters,
            "pinned",
            models.MessageActionResult(input.chat_id, input.message_id),
            _confirmed,
            "already pinned",
        )


class UnpinChatMessageOperation(_Mutation[models.MessageReferenceInput, models.MessageActionResult]):
    """Remove one selected message from the chat's pinned messages."""

    operation = "unpinChatMessage"
    contract = defs.UNPIN_CHAT_MESSAGE_DEFINITION
    empty = models.MessageActionResult

    async def invoke(
        self, call: Call, input: models.MessageReferenceInput
    ) -> MutationAttempt[models.MessageActionResult]:
        """Execute the unpin chat message operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or not _positive(input.message_id):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "message_id": str(input.message_id)}
        return await self._action(
            call,
            parameters,
            "unpinned",
            models.MessageActionResult(input.chat_id, input.message_id),
            _confirmed,
            "not pinned",
        )


class SendChatActionOperation(_Mutation[models.SendChatActionInput, models.ChatActionResult]):
    """Show a transient typing or upload status in a chat."""

    operation = "sendChatAction"
    contract = defs.SEND_CHAT_ACTION_DEFINITION
    empty = models.ChatActionResult

    async def invoke(
        self, call: Call, input: models.SendChatActionInput
    ) -> MutationAttempt[models.ChatActionResult]:
        """Execute the send chat action operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or input.action not in _CHAT_ACTIONS:
            return self._defect()
        parameters = {"chat_id": input.chat_id, "action": input.action}
        return await self._action(
            call, parameters, "sent", models.ChatActionResult(input.chat_id), _confirmed
        )


class AnswerCallbackQueryOperation(_Mutation[models.AnswerCallbackQueryInput, models.AnsweredQuery]):
    """Acknowledge a callback query and optionally show a notification."""

    operation = "answerCallbackQuery"
    contract = defs.ANSWER_CALLBACK_QUERY_DEFINITION
    empty = models.AnsweredQuery

    async def invoke(
        self, call: Call, input: models.AnswerCallbackQueryInput
    ) -> MutationAttempt[models.AnsweredQuery]:
        """Execute the answer callback query operation inside a Dex Step."""
        if not _identifier(input.query_id) or not _valid_text(input.text, 200):
            return self._defect()
        parameters = {"callback_query_id": input.query_id}
        if input.text:
            parameters["text"] = input.text
        return await self._action(call, parameters, "answered", models.AnsweredQuery(True), _confirmed)


class AnswerInlineQueryOperation(_Mutation[models.AnswerInlineQueryInput, models.AnsweredQuery]):
    """Send up to 50 JSON inline results for an inline query."""

    operation = "answerInlineQuery"
    contract = defs.ANSWER_INLINE_QUERY_DEFINITION
    empty = models.AnsweredQuery

    async def invoke(
        self, call: Call, input: models.AnswerInlineQueryInput
    ) -> MutationAttempt[models.AnsweredQuery]:
        """Execute the answer inline query operation inside a Dex Step."""
        if not _identifier(input.query_id) or not _inline_results(input.results_json):
            return self._defect()
        parameters = {"inline_query_id": input.query_id, "results": input.results_json}
        return await self._action(call, parameters, "answered", models.AnsweredQuery(True), _confirmed)


class GetFileOperation(_Query[models.GetFileInput, models.TelegramFile]):
    """Read Telegram file metadata without constructing a token-bearing download URL."""

    operation = "getFile"
    contract = defs.GET_FILE_DEFINITION
    empty = models.TelegramFile

    async def invoke(self, call: Call, input: models.GetFileInput) -> QueryAttempt[models.TelegramFile]:
        """Execute the get file operation inside a Dex Step."""
        if not (_identifier(input.file_id)):
            return self._defect()
        return await self._read(call, {"file_id": input.file_id}, _file, has_not_found=True)


class GetChatAdministratorsOperation(_Query[models.GetChatInput, models.ChatAdministrators]):
    """Read administrator user IDs and statuses without profile details."""

    operation = "getChatAdministrators"
    contract = defs.GET_CHAT_ADMINISTRATORS_DEFINITION
    empty = models.ChatAdministrators

    async def invoke(self, call: Call, input: models.GetChatInput) -> QueryAttempt[models.ChatAdministrators]:
        """Execute the get chat administrators operation inside a Dex Step."""
        if not (_valid_chat_id(input.chat_id)):
            return self._defect()
        return await self._read(call, {"chat_id": input.chat_id}, _administrators)


class GetChatMemberOperation(_Query[models.GetChatMemberInput, models.ChatMemberSummary]):
    """Read a member's numeric user ID and status."""

    operation = "getChatMember"
    contract = defs.GET_CHAT_MEMBER_DEFINITION
    empty = models.ChatMemberSummary

    async def invoke(
        self, call: Call, input: models.GetChatMemberInput
    ) -> QueryAttempt[models.ChatMemberSummary]:
        """Execute the get chat member operation inside a Dex Step."""
        if not (_valid_chat_id(input.chat_id) and _positive(input.user_id)):
            return self._defect()
        return await self._read(
            call, {"chat_id": input.chat_id, "user_id": str(input.user_id)}, _member, has_not_found=True
        )


class LeaveChatOperation(_Mutation[models.GetChatInput, models.ChatActionResult]):
    """Leave a group, supergroup, or channel accessible to the bot."""

    operation = "leaveChat"
    contract = defs.LEAVE_CHAT_DEFINITION
    empty = models.ChatActionResult

    async def invoke(
        self, call: Call, input: models.GetChatInput
    ) -> MutationAttempt[models.ChatActionResult]:
        """Execute the leave chat operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id):
            return self._defect()
        parameters = {"chat_id": input.chat_id}
        return await self._action(
            call, parameters, "left", models.ChatActionResult(input.chat_id), _confirmed
        )


class SetChatDescriptionOperation(_Mutation[models.SetChatDescriptionInput, models.ChatActionResult]):
    """Replace a chat's description."""

    operation = "setChatDescription"
    contract = defs.SET_CHAT_DESCRIPTION_DEFINITION
    empty = models.ChatActionResult

    async def invoke(
        self, call: Call, input: models.SetChatDescriptionInput
    ) -> MutationAttempt[models.ChatActionResult]:
        """Execute the set chat description operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or not (_valid_text(input.description, 255)):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "description": input.description}
        return await self._action(
            call, parameters, "updated", models.ChatActionResult(input.chat_id), _confirmed
        )


class SetChatTitleOperation(_Mutation[models.SetChatTitleInput, models.ChatActionResult]):
    """Replace a chat's title."""

    operation = "setChatTitle"
    contract = defs.SET_CHAT_TITLE_DEFINITION
    empty = models.ChatActionResult

    async def invoke(
        self, call: Call, input: models.SetChatTitleInput
    ) -> MutationAttempt[models.ChatActionResult]:
        """Execute the set chat title operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or not (
            bool(input.title.strip()) and _valid_text(input.title, 128)
        ):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "title": input.title}
        return await self._action(
            call, parameters, "updated", models.ChatActionResult(input.chat_id), _confirmed
        )


class SendAnimationOperation(_Limited[models.SendAnimationInput, models.SentMessage]):
    """Send animation to one bot-accessible chat with a bounded resend cap."""

    operation = "sendAnimation"
    contract = defs.SEND_ANIMATION_DEFINITION
    empty = models.SentMessage

    async def invoke(
        self, call: Call, input: models.SendAnimationInput
    ) -> MutationAttempt[models.SentMessage]:
        """Execute the send animation operation inside a Dex Step."""
        if (
            not _valid_chat_id(input.chat_id)
            or not _media(input.media)
            or not _valid_text(input.caption, 1024)
        ):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "animation": input.media}
        if input.caption:
            parameters["caption"] = input.caption
        return await self._send(call, parameters, _sent)


class SendAudioOperation(_Limited[models.SendAudioInput, models.SentMessage]):
    """Send audio to one bot-accessible chat with a bounded resend cap."""

    operation = "sendAudio"
    contract = defs.SEND_AUDIO_DEFINITION
    empty = models.SentMessage

    async def invoke(self, call: Call, input: models.SendAudioInput) -> MutationAttempt[models.SentMessage]:
        """Execute the send audio operation inside a Dex Step."""
        if (
            not _valid_chat_id(input.chat_id)
            or not _media(input.media)
            or not _valid_text(input.caption, 1024)
        ):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "audio": input.media}
        if input.caption:
            parameters["caption"] = input.caption
        return await self._send(call, parameters, _sent)


class SendDocumentOperation(_Limited[models.SendDocumentInput, models.SentMessage]):
    """Send document to one bot-accessible chat with a bounded resend cap."""

    operation = "sendDocument"
    contract = defs.SEND_DOCUMENT_DEFINITION
    empty = models.SentMessage

    async def invoke(
        self, call: Call, input: models.SendDocumentInput
    ) -> MutationAttempt[models.SentMessage]:
        """Execute the send document operation inside a Dex Step."""
        if (
            not _valid_chat_id(input.chat_id)
            or not _media(input.media)
            or not _valid_text(input.caption, 1024)
        ):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "document": input.media}
        if input.caption:
            parameters["caption"] = input.caption
        return await self._send(call, parameters, _sent)


class SendPhotoOperation(_Limited[models.SendPhotoInput, models.SentMessage]):
    """Send photo to one bot-accessible chat with a bounded resend cap."""

    operation = "sendPhoto"
    contract = defs.SEND_PHOTO_DEFINITION
    empty = models.SentMessage

    async def invoke(self, call: Call, input: models.SendPhotoInput) -> MutationAttempt[models.SentMessage]:
        """Execute the send photo operation inside a Dex Step."""
        if (
            not _valid_chat_id(input.chat_id)
            or not _media(input.media)
            or not _valid_text(input.caption, 1024)
        ):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "photo": input.media}
        if input.caption:
            parameters["caption"] = input.caption
        return await self._send(call, parameters, _sent)


class SendStickerOperation(_Limited[models.SendStickerInput, models.SentMessage]):
    """Send sticker to one bot-accessible chat with a bounded resend cap."""

    operation = "sendSticker"
    contract = defs.SEND_STICKER_DEFINITION
    empty = models.SentMessage

    async def invoke(self, call: Call, input: models.SendStickerInput) -> MutationAttempt[models.SentMessage]:
        """Execute the send sticker operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or not _media(input.media):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "sticker": input.media}
        return await self._send(call, parameters, _sent)


class SendVideoOperation(_Limited[models.SendVideoInput, models.SentMessage]):
    """Send video to one bot-accessible chat with a bounded resend cap."""

    operation = "sendVideo"
    contract = defs.SEND_VIDEO_DEFINITION
    empty = models.SentMessage

    async def invoke(self, call: Call, input: models.SendVideoInput) -> MutationAttempt[models.SentMessage]:
        """Execute the send video operation inside a Dex Step."""
        if (
            not _valid_chat_id(input.chat_id)
            or not _media(input.media)
            or not _valid_text(input.caption, 1024)
        ):
            return self._defect()
        parameters = {"chat_id": input.chat_id, "video": input.media}
        if input.caption:
            parameters["caption"] = input.caption
        return await self._send(call, parameters, _sent)


class SendLocationOperation(_Limited[models.SendLocationInput, models.SentMessage]):
    """Send location to one bot-accessible chat with a bounded resend cap."""

    operation = "sendLocation"
    contract = defs.SEND_LOCATION_DEFINITION
    empty = models.SentMessage

    async def invoke(
        self, call: Call, input: models.SendLocationInput
    ) -> MutationAttempt[models.SentMessage]:
        """Execute the send location operation inside a Dex Step."""
        if (
            not _valid_chat_id(input.chat_id)
            or not math.isfinite(input.latitude)
            or not -90 <= input.latitude <= 90
            or not math.isfinite(input.longitude)
            or not -180 <= input.longitude <= 180
        ):
            return self._defect()
        parameters = {
            "chat_id": input.chat_id,
            "latitude": _coordinate(input.latitude),
            "longitude": _coordinate(input.longitude),
        }
        return await self._send(call, parameters, _sent)


class SendMediaGroupOperation(_Limited[models.SendMediaGroupInput, models.SentMessages]):
    """Send media group to one bot-accessible chat with a bounded resend cap."""

    operation = "sendMediaGroup"
    contract = defs.SEND_MEDIA_GROUP_DEFINITION
    empty = models.SentMessages

    async def invoke(
        self, call: Call, input: models.SendMediaGroupInput
    ) -> MutationAttempt[models.SentMessages]:
        """Execute the send media group operation inside a Dex Step."""
        if not _valid_chat_id(input.chat_id) or not 2 <= len(input.media) <= 10:
            return self._defect()
        if any(
            item.type not in ("photo", "video")
            or not _media(item.media)
            or not _valid_text(item.caption, 1024)
            for item in input.media
        ):
            return self._defect()
        return await self._send(
            call, {"chat_id": input.chat_id, "media": _media_group_json(input.media)}, _album
        )
