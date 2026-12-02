# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_GUILD_MEMBER_ROLE_DEFINITION, ADD_REACTION_DEFINITION, BAN_GUILD_MEMBER_DEFINITION, CREATE_GUILD_CHANNEL_DEFINITION, CREATE_MESSAGE_DEFINITION, DELETE_CHANNEL_DEFINITION, DELETE_MESSAGE_DEFINITION, GET_CHANNEL_DEFINITION, GET_MESSAGE_DEFINITION, KICK_GUILD_MEMBER_DEFINITION, LIST_CHANNEL_MESSAGES_DEFINITION, LIST_GUILD_CHANNELS_DEFINITION, LIST_GUILD_MEMBERS_DEFINITION, REMOVE_GUILD_MEMBER_ROLE_DEFINITION, TIMEOUT_GUILD_MEMBER_DEFINITION, UNBAN_GUILD_MEMBER_DEFINITION, UPDATE_CHANNEL_DEFINITION
from ..models import AddReactionInput, AddedReaction, BanGuildMemberInput, Channel, CreateGuildChannelInput, CreateMessageInput, DeleteChannelInput, DeleteMessageInput, DeletedMessage, GetChannelInput, GetMessageInput, GuildChannels, GuildMemberChange, GuildMemberPage, GuildMemberRoleInput, KickGuildMemberInput, ListChannelMessagesInput, ListGuildChannelsInput, ListGuildMembersInput, Message, MessagePage, TimeoutGuildMemberInput, UnbanGuildMemberInput, UpdateChannelInput

class Connection:

    __slots__ = ('_list_guild_members', '_ban_guild_member', '_kick_guild_member', '_add_guild_member_role', '_remove_guild_member_role', '_timeout_guild_member', '_unban_guild_member', '_list_guild_channels', '_create_guild_channel', '_update_channel', '_delete_channel', '_get_message', '_delete_message', '_get_channel', '_list_channel_messages', '_create_message', '_add_reaction', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_guild_members: Query[ListGuildMembersInput, GuildMemberPage],
        ban_guild_member: Mutation[BanGuildMemberInput, GuildMemberChange],
        kick_guild_member: Mutation[KickGuildMemberInput, GuildMemberChange],
        add_guild_member_role: Mutation[GuildMemberRoleInput, GuildMemberChange],
        remove_guild_member_role: Mutation[GuildMemberRoleInput, GuildMemberChange],
        timeout_guild_member: Mutation[TimeoutGuildMemberInput, GuildMemberChange],
        unban_guild_member: Mutation[UnbanGuildMemberInput, GuildMemberChange],
        list_guild_channels: Query[ListGuildChannelsInput, GuildChannels],
        create_guild_channel: Mutation[CreateGuildChannelInput, Channel],
        update_channel: Mutation[UpdateChannelInput, Channel],
        delete_channel: Mutation[DeleteChannelInput, Channel],
        get_message: Query[GetMessageInput, Message],
        delete_message: Mutation[DeleteMessageInput, DeletedMessage],
        get_channel: Query[GetChannelInput, Channel],
        list_channel_messages: Query[ListChannelMessagesInput, MessagePage],
        create_message: Mutation[CreateMessageInput, Message],
        add_reaction: Mutation[AddReactionInput, AddedReaction],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_guild_members is None or ban_guild_member is None or kick_guild_member is None or add_guild_member_role is None or remove_guild_member_role is None or timeout_guild_member is None or unban_guild_member is None or list_guild_channels is None or create_guild_channel is None or update_channel is None or delete_channel is None or get_message is None or delete_message is None or get_channel is None or list_channel_messages is None or create_message is None or add_reaction is None:
            raise ValueError("Discord connection provider and operations are required")
        if list_guild_members.definition().operation != LIST_GUILD_MEMBERS_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if ban_guild_member.definition().operation != BAN_GUILD_MEMBER_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if kick_guild_member.definition().operation != KICK_GUILD_MEMBER_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if add_guild_member_role.definition().operation != ADD_GUILD_MEMBER_ROLE_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if remove_guild_member_role.definition().operation != REMOVE_GUILD_MEMBER_ROLE_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if timeout_guild_member.definition().operation != TIMEOUT_GUILD_MEMBER_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if unban_guild_member.definition().operation != UNBAN_GUILD_MEMBER_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if list_guild_channels.definition().operation != LIST_GUILD_CHANNELS_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if create_guild_channel.definition().operation != CREATE_GUILD_CHANNEL_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if update_channel.definition().operation != UPDATE_CHANNEL_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if delete_channel.definition().operation != DELETE_CHANNEL_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if get_message.definition().operation != GET_MESSAGE_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if delete_message.definition().operation != DELETE_MESSAGE_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if get_channel.definition().operation != GET_CHANNEL_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if list_channel_messages.definition().operation != LIST_CHANNEL_MESSAGES_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if create_message.definition().operation != CREATE_MESSAGE_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        if add_reaction.definition().operation != ADD_REACTION_DEFINITION.operation:
            raise ValueError("Discord connection operation identity differs")
        self.reference = reference
        self._list_guild_members = list_guild_members
        self._ban_guild_member = ban_guild_member
        self._kick_guild_member = kick_guild_member
        self._add_guild_member_role = add_guild_member_role
        self._remove_guild_member_role = remove_guild_member_role
        self._timeout_guild_member = timeout_guild_member
        self._unban_guild_member = unban_guild_member
        self._list_guild_channels = list_guild_channels
        self._create_guild_channel = create_guild_channel
        self._update_channel = update_channel
        self._delete_channel = delete_channel
        self._get_message = get_message
        self._delete_message = delete_message
        self._get_channel = get_channel
        self._list_channel_messages = list_channel_messages
        self._create_message = create_message
        self._add_reaction = add_reaction
        self._client = client

    def list_guild_members(self) -> Query[ListGuildMembersInput, GuildMemberPage]:
        return self._list_guild_members

    def ban_guild_member(self) -> Mutation[BanGuildMemberInput, GuildMemberChange]:
        return self._ban_guild_member

    def kick_guild_member(self) -> Mutation[KickGuildMemberInput, GuildMemberChange]:
        return self._kick_guild_member

    def add_guild_member_role(self) -> Mutation[GuildMemberRoleInput, GuildMemberChange]:
        return self._add_guild_member_role

    def remove_guild_member_role(self) -> Mutation[GuildMemberRoleInput, GuildMemberChange]:
        return self._remove_guild_member_role

    def timeout_guild_member(self) -> Mutation[TimeoutGuildMemberInput, GuildMemberChange]:
        return self._timeout_guild_member

    def unban_guild_member(self) -> Mutation[UnbanGuildMemberInput, GuildMemberChange]:
        return self._unban_guild_member

    def list_guild_channels(self) -> Query[ListGuildChannelsInput, GuildChannels]:
        return self._list_guild_channels

    def create_guild_channel(self) -> Mutation[CreateGuildChannelInput, Channel]:
        return self._create_guild_channel

    def update_channel(self) -> Mutation[UpdateChannelInput, Channel]:
        return self._update_channel

    def delete_channel(self) -> Mutation[DeleteChannelInput, Channel]:
        return self._delete_channel

    def get_message(self) -> Query[GetMessageInput, Message]:
        return self._get_message

    def delete_message(self) -> Mutation[DeleteMessageInput, DeletedMessage]:
        return self._delete_message

    def get_channel(self) -> Query[GetChannelInput, Channel]:
        return self._get_channel

    def list_channel_messages(self) -> Query[ListChannelMessagesInput, MessagePage]:
        return self._list_channel_messages

    def create_message(self) -> Mutation[CreateMessageInput, Message]:
        return self._create_message

    def add_reaction(self) -> Mutation[AddReactionInput, AddedReaction]:
        return self._add_reaction

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "discord.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Discord connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.discord.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Discord client is required")
    return Connection(reference, client.list_guild_members(), client.ban_guild_member(), client.kick_guild_member(), client.add_guild_member_role(), client.remove_guild_member_role(), client.timeout_guild_member(), client.unban_guild_member(), client.list_guild_channels(), client.create_guild_channel(), client.update_channel(), client.delete_channel(), client.get_message(), client.delete_message(), client.get_channel(), client.list_channel_messages(), client.create_message(), client.add_reaction(), client)

setattr(new_connection, '__module__', 'dex_connectors.discord.connection')


def new_connection_with_operations(
    list_guild_members: Query[ListGuildMembersInput, GuildMemberPage],
    ban_guild_member: Mutation[BanGuildMemberInput, GuildMemberChange],
    kick_guild_member: Mutation[KickGuildMemberInput, GuildMemberChange],
    add_guild_member_role: Mutation[GuildMemberRoleInput, GuildMemberChange],
    remove_guild_member_role: Mutation[GuildMemberRoleInput, GuildMemberChange],
    timeout_guild_member: Mutation[TimeoutGuildMemberInput, GuildMemberChange],
    unban_guild_member: Mutation[UnbanGuildMemberInput, GuildMemberChange],
    list_guild_channels: Query[ListGuildChannelsInput, GuildChannels],
    create_guild_channel: Mutation[CreateGuildChannelInput, Channel],
    update_channel: Mutation[UpdateChannelInput, Channel],
    delete_channel: Mutation[DeleteChannelInput, Channel],
    get_message: Query[GetMessageInput, Message],
    delete_message: Mutation[DeleteMessageInput, DeletedMessage],
    get_channel: Query[GetChannelInput, Channel],
    list_channel_messages: Query[ListChannelMessagesInput, MessagePage],
    create_message: Mutation[CreateMessageInput, Message],
    add_reaction: Mutation[AddReactionInput, AddedReaction],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_guild_members, ban_guild_member, kick_guild_member, add_guild_member_role, remove_guild_member_role, timeout_guild_member, unban_guild_member, list_guild_channels, create_guild_channel, update_channel, delete_channel, get_message, delete_message, get_channel, list_channel_messages, create_message, add_reaction)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.discord.connection')


class CredentialMaterialError(ValueError):
    "Stored Discord credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Discord stored credential does not match the connector credential fields")
        if set(material) - set(('bot_token',)):
            raise CredentialMaterialError("Discord stored credential does not match the connector credential fields")
        bot_token = material.get("bot_token")
        if bot_token is not None and not (isinstance(bot_token, str)):
            raise CredentialMaterialError("Discord credential bot_token has an invalid type")
        if not bot_token:
            raise CredentialMaterialError("Discord credential bot_token is required")
        return Credentials(SecretString(bot_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Discord connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Discord project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Discord project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.discord.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"endpoint", "maxResponseBytes"}:
        raise ValueError("Discord configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "endpoint" in value:
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Discord configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Discord configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
