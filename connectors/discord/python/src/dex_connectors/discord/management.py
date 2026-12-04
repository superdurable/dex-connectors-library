# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Discord server membership, channel lifecycle, and message operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import replace
from functools import partial
from typing import Any, TypeVar

import httpx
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

from ._generated import definitions
from .client import USER_AGENT, Client, FencedExchange, ProviderResponse
from .models import (
    BanGuildMemberInput,
    Channel,
    CreateGuildChannelInput,
    DeleteChannelInput,
    DeletedMessage,
    DeleteMessageInput,
    GetMessageInput,
    GuildChannels,
    GuildMember,
    GuildMemberChange,
    GuildMemberPage,
    GuildMemberRoleInput,
    KickGuildMemberInput,
    ListGuildChannelsInput,
    ListGuildMembersInput,
    Message,
    TimeoutGuildMemberInput,
    UnbanGuildMemberInput,
    UpdateChannelInput,
)
from .operations import (
    _channel,
    _channel_item,
    _classify,
    _decode_json,
    _failure,
    _invoke,
    _message,
    _message_timestamp,
    _mutation_outcome,
    _query_outcome,
    _snowflake,
)

_Output = TypeVar("_Output")
_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))
_TIMESTAMP = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:[.,](\d+))?(Z|[+-]\d\d:\d\d)")


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Discord client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation definition."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Discord client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation definition."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the stable Call ID as the logical write key."""
        return IdempotencyKey(call_id)


class ListGuildMembersOperation(_Query):
    """Read one bounded page of server members."""

    _definition = definitions.LIST_GUILD_MEMBERS_DEFINITION

    async def invoke(self, call: Call, input: ListGuildMembersInput) -> QueryAttempt[GuildMemberPage]:
        """Return member summaries and a cursor when the page is full."""
        empty = GuildMemberPage()
        if (
            not _ids(input.guild_id)
            or not 0 <= input.limit <= 1000
            or (input.after_user_id and not _ids(input.after_user_id))
        ):
            return _query_defect(call, empty)
        limit = input.limit or 100
        path = f"/guilds/{input.guild_id}/members?limit={limit}"
        if input.after_user_id:
            path += "&after=" + input.after_user_id
        return await _read(
            self.client, call, path, input.guild_id, empty, "listed", partial(_member_page, limit=limit)
        )


class BanGuildMemberOperation(_Mutation):
    """Ban one user without deleting previous messages."""

    _definition = definitions.BAN_GUILD_MEMBER_DEFINITION

    async def invoke(self, call: Call, input: BanGuildMemberInput) -> MutationAttempt[GuildMemberChange]:
        """Confirm the ban for the specified member."""
        path = f"/guilds/{input.guild_id}/bans/{input.user_id}"
        return await _member_action(
            self.client, call, "PUT", path, "banned", GuildMemberChange(input.guild_id, input.user_id)
        )


class KickGuildMemberOperation(_Mutation):
    """Remove one member from a server."""

    _definition = definitions.KICK_GUILD_MEMBER_DEFINITION

    async def invoke(self, call: Call, input: KickGuildMemberInput) -> MutationAttempt[GuildMemberChange]:
        """Return the removed member identity."""
        path = _member_path(input.guild_id, input.user_id)
        return await _member_action(
            self.client, call, "DELETE", path, "kicked", GuildMemberChange(input.guild_id, input.user_id)
        )


class AddGuildMemberRoleOperation(_Mutation):
    """Add one role to a server member."""

    _definition = definitions.ADD_GUILD_MEMBER_ROLE_DEFINITION

    async def invoke(self, call: Call, input: GuildMemberRoleInput) -> MutationAttempt[GuildMemberChange]:
        """Return the updated membership and role identities."""
        return await _role_action(self.client, call, input, "PUT", "added")


class RemoveGuildMemberRoleOperation(_Mutation):
    """Remove one role from a server member."""

    _definition = definitions.REMOVE_GUILD_MEMBER_ROLE_DEFINITION

    async def invoke(self, call: Call, input: GuildMemberRoleInput) -> MutationAttempt[GuildMemberChange]:
        """Return the updated membership and role identities."""
        return await _role_action(self.client, call, input, "DELETE", "removed")


class TimeoutGuildMemberOperation(_Mutation):
    """Set an absolute member communication timeout."""

    _definition = definitions.TIMEOUT_GUILD_MEMBER_DEFINITION

    async def invoke(self, call: Call, input: TimeoutGuildMemberInput) -> MutationAttempt[GuildMemberChange]:
        """Require Discord to confirm the requested timeout instant."""
        try:
            _timestamp(input.timeout_until)
        except ValueError:
            return _mutation_defect(call, GuildMemberChange())
        change = GuildMemberChange(input.guild_id, input.user_id, timeout_until=input.timeout_until)
        return await _member_action(
            self.client,
            call,
            "PATCH",
            _member_path(input.guild_id, input.user_id),
            "timedOut",
            change,
            {"communication_disabled_until": input.timeout_until},
        )


class UnbanGuildMemberOperation(_Mutation):
    """Remove one user's server ban."""

    _definition = definitions.UNBAN_GUILD_MEMBER_DEFINITION

    async def invoke(self, call: Call, input: UnbanGuildMemberInput) -> MutationAttempt[GuildMemberChange]:
        """Return the unbanned user identity."""
        path = f"/guilds/{input.guild_id}/bans/{input.user_id}"
        return await _member_action(
            self.client, call, "DELETE", path, "unbanned", GuildMemberChange(input.guild_id, input.user_id)
        )


class ListGuildChannelsOperation(_Query):
    """Read the visible channels in one server."""

    _definition = definitions.LIST_GUILD_CHANNELS_DEFINITION

    async def invoke(self, call: Call, input: ListGuildChannelsInput) -> QueryAttempt[GuildChannels]:
        """Return channels with the requested server identity."""
        empty = GuildChannels()
        if not _ids(input.guild_id):
            return _query_defect(call, empty)
        return await _read(
            self.client,
            call,
            f"/guilds/{input.guild_id}/channels",
            input.guild_id,
            empty,
            "listed",
            partial(_guild_channels, guild_id=input.guild_id),
        )


class UpdateChannelOperation(_Mutation):
    """Replace the name or topic of one channel."""

    _definition = definitions.UPDATE_CHANNEL_DEFINITION

    async def invoke(self, call: Call, input: UpdateChannelInput) -> MutationAttempt[Channel]:
        """Accept an explicit empty topic and verify the returned replacement."""
        if (
            not _ids(input.channel_id)
            or (input.name is None and input.topic is None)
            or (input.name is not None and not _channel_name(input.name))
            or (input.topic is not None and not _valid_unicode(input.topic, 1024))
        ):
            return _mutation_defect(call, Channel())
        payload = {
            key: value for key, value in (("name", input.name), ("topic", input.topic)) if value is not None
        }
        return await _channel_write(
            self.client,
            call,
            input.channel_id,
            "PATCH",
            "updated",
            partial(_updated_channel, input=input),
            payload,
        )


class DeleteChannelOperation(_Mutation):
    """Delete one channel by ID."""

    _definition = definitions.DELETE_CHANNEL_DEFINITION

    async def invoke(self, call: Call, input: DeleteChannelInput) -> MutationAttempt[Channel]:
        """Return the channel confirmed by Discord."""
        if not _ids(input.channel_id):
            return _mutation_defect(call, Channel())
        return await _channel_write(
            self.client,
            call,
            input.channel_id,
            "DELETE",
            "deleted",
            partial(_channel, channel_id=input.channel_id),
        )


class GetMessageOperation(_Query):
    """Read one message by channel and ID."""

    _definition = definitions.GET_MESSAGE_DEFINITION

    async def invoke(self, call: Call, input: GetMessageInput) -> QueryAttempt[Message]:
        """Return the message matching both requested IDs."""
        if not _ids(input.channel_id, input.message_id):
            return _query_defect(call, Message())
        return await _read(
            self.client,
            call,
            _message_path(input.channel_id, input.message_id),
            input.message_id,
            Message(),
            "found",
            partial(_requested_message, input=input),
        )


class DeleteMessageOperation(_Mutation):
    """Delete the selected message."""

    _definition = definitions.DELETE_MESSAGE_DEFINITION

    async def invoke(self, call: Call, input: DeleteMessageInput) -> MutationAttempt[DeletedMessage]:
        """Return the channel and message IDs after a successful deletion."""
        empty = DeletedMessage()
        if not _ids(input.channel_id, input.message_id):
            return _mutation_defect(call, empty)
        branch, _, failure, delay, receipt = await _invoke(
            self.client,
            call,
            call.operation.operation_id,
            "DELETE",
            _message_path(input.channel_id, input.message_id),
            input.message_id,
        )
        if branch:
            return _mutation_outcome(branch, empty, failure, delay, receipt)
        return MutationAttempt.branch_result(
            "deleted", DeletedMessage(input.channel_id, input.message_id), receipt
        )


class CreateGuildChannelOperation(_Mutation):
    """Create one server text channel with a bounded send budget."""

    _definition = definitions.CREATE_GUILD_CHANNEL_DEFINITION

    async def invoke(self, call: Call, input: CreateGuildChannelInput) -> MutationAttempt[Channel]:
        """Read back a checkpointed channel ID before considering any resend."""
        if not _ids(input.guild_id) or not _channel_name(input.name) or not _valid_unicode(input.topic, 1024):
            return _mutation_defect(call, Channel())
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_defect(call, Channel())
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(call, FailureKind.AVAILABILITY)
        if decision.marker is not None and decision.marker.provider_id:
            return await _read_created_channel(self.client, call, input, decision.marker.provider_id)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(call)
        prior = decision.prior_send_upper_bound
        token, failure, _ = await self.client.resolve_token(call, call.operation.operation_id)
        if not token:
            if prior:
                return _retry(call, FailureKind.AVAILABILITY)
            if decision.kind == DecisionKind.SEND_ALLOWED:
                try:
                    await fence.record_not_sent()
                except (CheckpointError, DispatchNotAllowedError):
                    pass  # No provider request was made.
            return MutationAttempt.branch_result("defect", Channel(), Receipt(), failure)
        payload: dict[str, object] = {"name": input.name, "type": 0}
        if input.topic:
            payload["topic"] = input.topic
        path = f"/guilds/{input.guild_id}/channels"
        try:
            request = self.client.http_client.build_request(
                "POST",
                self.client.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Bot " + token,
                    "Content-Type": "application/json",
                    "User-Agent": USER_AGENT,
                },
                content=json.dumps(payload).encode(),
            )
        except (httpx.HTTPError, ValueError, TypeError):
            return _retry(call, FailureKind.LOCAL_DEFECT)
        send = partial(self.client.send_fenced, request, [])
        try:
            exchange = await fence.dispatch(lambda _deadline: send())
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return _retry(call, FailureKind.AVAILABILITY)
        return await _created_channel(self.client, call, input, fence, prior, exchange)


async def _created_channel(
    client: Client,
    call: Call,
    input: CreateGuildChannelInput,
    fence: Fence,
    prior: int,
    exchange: FencedExchange,
) -> MutationAttempt[Channel]:
    status = exchange.status_code
    error_body_exceeded = exchange.read_error == "tooLarge" and not 200 <= status < 300
    if exchange.read_error and not error_body_exceeded:
        return _unknown(call, prior)
    operation = call.operation.operation_id
    if status in (429, 503):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            pass  # Discord explicitly refused to process this send.
        _, failure, delay = _classify(
            ProviderResponse(status, exchange.headers, exchange.body), operation, client.now()
        )
        return MutationAttempt.retry(failure, delay)
    if status == 408 or status >= 500:
        _, _, delay = _classify(
            ProviderResponse(status, exchange.headers, exchange.body), operation, client.now()
        )
        return _unknown(call, prior, delay)
    if not 200 <= status < 300:
        if prior or not _definite_creation_refusal(exchange):
            return _unknown(call, prior)
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _retry(call, FailureKind.AVAILABILITY)
        _, failure, _ = _classify(
            ProviderResponse(status, exchange.headers, exchange.body), operation, client.now()
        )
        return MutationAttempt.branch_result(
            "providerRejected", Channel(), client.receipt(call, input.guild_id), failure
        )
    try:
        fields = _object(_decode_json(exchange.body))
        identity = _optional_text(fields, "id")
        _typed_channel_fields(fields)
    except (ValueError, TypeError):
        return _unknown(call, prior)
    if not _ids(identity):
        return _unknown(call, prior)
    try:
        await fence.record_provider_id(identity)
    except CheckpointError:
        pass  # The returned ID still permits a read-back in this attempt.
    try:
        value = _channel_item(fields, identity)
        _match_created(value, input)
    except (ValueError, TypeError):
        return await _read_created_channel(client, call, input, identity)
    return MutationAttempt.branch_result("created", value, client.receipt(call, identity))


async def _read_created_channel(
    client: Client,
    call: Call,
    input: CreateGuildChannelInput,
    identity: str,
) -> MutationAttempt[Channel]:
    if not _ids(identity):
        return _uncertain(call)
    branch, response, failure, delay, receipt = await _invoke(
        client,
        call,
        call.operation.operation_id,
        "GET",
        f"/channels/{identity}",
        identity,
    )
    if branch == "retry" and failure is not None:
        return MutationAttempt.retry(failure, delay)
    if branch or response is None:
        return _uncertain(call)
    try:
        value = _channel(response.body, identity)
        _match_created(value, input)
    except (ValueError, TypeError):
        return _uncertain(call)
    return MutationAttempt.branch_result("created", value, receipt)


def _match_created(channel: Channel, input: CreateGuildChannelInput) -> None:
    if channel.guild_id != input.guild_id or channel.name != input.name or channel.type != 0:
        raise ValueError("unconfirmed channel identity")


async def _role_action(
    client: Client,
    call: Call,
    input: GuildMemberRoleInput,
    method: str,
    success: str,
) -> MutationAttempt[GuildMemberChange]:
    path = _member_path(input.guild_id, input.user_id) + "/roles/" + input.role_id
    change = GuildMemberChange(input.guild_id, input.user_id, input.role_id)
    return await _member_action(client, call, method, path, success, change)


async def _member_action(
    client: Client,
    call: Call,
    method: str,
    path: str,
    success: str,
    change: GuildMemberChange,
    payload: dict[str, str] | None = None,
) -> MutationAttempt[GuildMemberChange]:
    empty = GuildMemberChange()
    if not _ids(change.guild_id, change.user_id) or (change.role_id and not _ids(change.role_id)):
        return _mutation_defect(call, empty)
    branch, response, failure, delay, receipt = await _invoke(
        client,
        call,
        call.operation.operation_id,
        method,
        path,
        change.user_id,
        json.dumps(payload).encode() if payload is not None else None,
    )
    if branch:
        return _mutation_outcome(branch, empty, failure, delay, receipt)
    if change.timeout_until:
        assert response is not None
        try:
            member = _object(_decode_json(response.body))
            user = _object(member["user"] if member.get("user") is not None else {})
            identity = _optional_text(user, "id")
            if (identity and identity != change.user_id) or _timestamp(
                _optional_text(member, "communication_disabled_until")
            ) != _timestamp(change.timeout_until):
                raise ValueError("timeout does not match")
        except (ValueError, TypeError):
            return _retry(call, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(success, change, receipt)


async def _channel_write(
    client: Client,
    call: Call,
    identity: str,
    method: str,
    success: str,
    decode: Callable[[bytes], Channel],
    payload: dict[str, str] | None = None,
) -> MutationAttempt[Channel]:
    branch, response, failure, delay, receipt = await _invoke(
        client,
        call,
        call.operation.operation_id,
        method,
        f"/channels/{identity}",
        identity,
        json.dumps(payload).encode() if payload is not None else None,
    )
    if branch:
        return _mutation_outcome(branch, Channel(), failure, delay, receipt)
    assert response is not None
    try:
        value = decode(response.body)
    except (ValueError, TypeError):
        return _retry(call, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(success, value, receipt)


async def _read(
    client: Client,
    call: Call,
    path: str,
    identity: str,
    empty: _Output,
    success: str,
    decode: Callable[[bytes], _Output],
) -> QueryAttempt[_Output]:
    operation = call.operation.operation_id
    branch, response, failure, delay, receipt = await _invoke(client, call, operation, "GET", path, identity)
    if branch:
        return _query_outcome(branch, empty, failure, delay, receipt)
    assert response is not None
    try:
        value = decode(response.body)
    except (ValueError, TypeError):
        return _query_outcome(
            "invalidResponse",
            empty,
            _failure(operation, FailureKind.PROTOCOL, "Discord returned an invalid response"),
            0,
            receipt,
        )
    return QueryAttempt.branch_result(success, value, receipt)


def _member_page(body: bytes, *, limit: int) -> GuildMemberPage:
    entries = _decode_json(body)
    if not isinstance(entries, list) or len(entries) > limit:
        raise ValueError("invalid member page")
    members: list[GuildMember] = []
    for entry in entries:
        item = _object(entry)
        user_id = _optional_text(_object(item["user"] if item.get("user") is not None else {}), "id")
        roles = item.get("roles")
        if roles is None:
            roles = []
        if not isinstance(roles, list) or not _ids(user_id, *roles):
            raise ValueError("invalid member identity or role")
        timeout = _optional_text(item, "communication_disabled_until")
        if timeout:
            _timestamp(timeout)
        members.append(GuildMember(user_id, _optional_text(item, "nick"), tuple(roles), timeout))
    return GuildMemberPage(tuple(members), members[-1].user_id if len(members) == limit else "")


def _guild_channels(body: bytes, *, guild_id: str) -> GuildChannels:
    entries = _decode_json(body)
    if not isinstance(entries, list):
        raise ValueError("invalid channel page")
    channels: list[Channel] = []
    for item in entries:
        channel = _channel_item(item)
        if channel.guild_id and channel.guild_id != guild_id:
            raise ValueError("channel belongs to a different server")
        channels.append(replace(channel, guild_id=guild_id))
    return GuildChannels(tuple(channels))


def _requested_message(body: bytes, *, input: GetMessageInput) -> Message:
    message = _message(_decode_json(body), input.channel_id)
    if message.id != input.message_id:
        raise ValueError("different message")
    return message


def _updated_channel(body: bytes, *, input: UpdateChannelInput) -> Channel:
    value = _channel(body, input.channel_id)
    if (input.name is not None and value.name != input.name) or (
        input.topic is not None and value.topic != input.topic
    ):
        raise ValueError("different channel update")
    return value


def _definite_creation_refusal(exchange: FencedExchange) -> bool:
    if exchange.read_error or exchange.status_code not in _REFUSAL_STATUSES:
        return False
    try:
        fields = _object(_decode_json(exchange.body))
        code = fields.get("code")
        return (
            type(code) is int
            and code > 0
            and bool(_optional_text(fields, "message"))
            and not _optional_text(fields, "id")
        )
    except (ValueError, TypeError):
        return False


def _typed_channel_fields(fields: dict[str, Any]) -> None:
    for key in ("guild_id", "name", "topic", "last_message_id"):
        _optional_text(fields, key)
    if fields.get("type") is not None and type(fields["type"]) is not int:
        raise ValueError("invalid channel type")


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    return value


def _optional_text(fields: dict[str, Any], key: str) -> str:
    value = fields.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected a string")
    return value


def _ids(*values: str) -> bool:
    try:
        for value in values:
            _snowflake("id", value)
    except ValueError:
        return False
    return True


def _valid_unicode(value: str, limit: int) -> bool:
    try:
        value.encode("utf8")
    except UnicodeError:
        return False
    return len(value) <= limit


def _channel_name(value: str) -> bool:
    return bool(value.strip()) and _valid_unicode(value, 100)


def _timestamp(value: str) -> tuple[object, str]:
    parts = _TIMESTAMP.fullmatch(value)
    if parts is None:
        raise ValueError("expected an RFC3339 timestamp")
    seconds, fraction, zone = parts.groups()
    return _message_timestamp(seconds + zone), (fraction or "")[:9].rstrip("0")


def _member_path(guild_id: str, user_id: str) -> str:
    return f"/guilds/{guild_id}/members/{user_id}"


def _message_path(channel_id: str, message_id: str) -> str:
    return f"/channels/{channel_id}/messages/{message_id}"


def _query_defect(call: Call, empty: _Output) -> QueryAttempt[_Output]:
    failure = _failure(
        call.operation.operation_id, FailureKind.VALIDATION, "Discord operation input is invalid"
    )
    return QueryAttempt.branch_result("defect", empty, Receipt(), failure)


def _mutation_defect(call: Call, empty: _Output) -> MutationAttempt[_Output]:
    failure = _failure(
        call.operation.operation_id, FailureKind.VALIDATION, "Discord operation input is invalid"
    )
    return MutationAttempt.branch_result("defect", empty, Receipt(), failure)


def _retry(call: Call, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(
        _failure(call.operation.operation_id, kind, "Discord operation will retry"), delay
    )


def _uncertain(call: Call) -> MutationAttempt[Channel]:
    failure = _failure(
        call.operation.operation_id, FailureKind.TRANSPORT, "Discord channel creation may have succeeded"
    )
    return MutationAttempt.uncertain(
        Channel(), failure, Receipt(call_id=call.id, idempotency_key=call.idempotency_key, provider="discord")
    )


def _unknown(call: Call, prior: int, delay: float = 0) -> MutationAttempt[Channel]:
    return _uncertain(call) if prior + 1 >= call.max_sends else _retry(call, FailureKind.AVAILABILITY, delay)
