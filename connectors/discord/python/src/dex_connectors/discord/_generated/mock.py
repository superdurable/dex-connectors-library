# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AddReactionInput, AddedReaction, BanGuildMemberInput, Channel, CreateGuildChannelInput, CreateMessageInput, DeleteChannelInput, DeleteMessageInput, DeletedMessage, GetChannelInput, GetMessageInput, GuildChannels, GuildMember, GuildMemberChange, GuildMemberPage, GuildMemberRoleInput, KickGuildMemberInput, ListChannelMessagesInput, ListGuildChannelsInput, ListGuildMembersInput, Message, MessageAuthor, MessagePage, TimeoutGuildMemberInput, UnbanGuildMemberInput, UpdateChannelInput
from .definitions import CONNECTOR_ID, ADDED, ADD_GUILD_MEMBER_ROLE_DEFINITION, ADD_REACTION_DEFINITION, BANNED, BAN_GUILD_MEMBER_DEFINITION, CREATED, CREATE_GUILD_CHANNEL_DEFINITION, CREATE_MESSAGE_DEFINITION, DEFECT, DELETED, DELETE_CHANNEL_DEFINITION, DELETE_MESSAGE_DEFINITION, FOUND, GET_CHANNEL_DEFINITION, GET_MESSAGE_DEFINITION, INVALID_RESPONSE, KICKED, KICK_GUILD_MEMBER_DEFINITION, LISTED, LIST_CHANNEL_MESSAGES_DEFINITION, LIST_GUILD_CHANNELS_DEFINITION, LIST_GUILD_MEMBERS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_GUILD_MEMBER_ROLE_DEFINITION, TIMED_OUT, TIMEOUT_GUILD_MEMBER_DEFINITION, UNBANNED, UNBAN_GUILD_MEMBER_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CHANNEL_DEFINITION

def list_guild_members_listed(value: GuildMemberPage, failure: Failure | None = None) -> Case[GuildMemberPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_guild_members_listed, '__module__', "dex_connectors.discord.discordmock")

def list_guild_members_not_found(value: GuildMemberPage, failure: Failure | None = None) -> Case[GuildMemberPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_guild_members_not_found, '__module__', "dex_connectors.discord.discordmock")

def list_guild_members_provider_rejected(value: GuildMemberPage, failure: Failure | None = None) -> Case[GuildMemberPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_guild_members_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def list_guild_members_invalid_response(value: GuildMemberPage, failure: Failure | None = None) -> Case[GuildMemberPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_guild_members_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def list_guild_members_defect(value: GuildMemberPage, failure: Failure | None = None) -> Case[GuildMemberPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_guild_members_defect, '__module__', "dex_connectors.discord.discordmock")

def list_guild_members_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildMemberPage]:
    return Case.retry(failure, after_seconds)

setattr(list_guild_members_retry, '__module__', "dex_connectors.discord.discordmock")

def list_guild_members_default() -> Case[GuildMemberPage]:
    return Case.branch_result(LISTED, GuildMemberPage(members=(GuildMember(user_id='400000000000000001', nickname='releasebot', role_ids=()),)))

setattr(list_guild_members_default, '__module__', "dex_connectors.discord.discordmock")

def ban_guild_member_banned(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(BANNED, value, failure)

setattr(ban_guild_member_banned, '__module__', "dex_connectors.discord.discordmock")

def ban_guild_member_not_found(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(ban_guild_member_not_found, '__module__', "dex_connectors.discord.discordmock")

def ban_guild_member_provider_rejected(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(ban_guild_member_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def ban_guild_member_defect(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(ban_guild_member_defect, '__module__', "dex_connectors.discord.discordmock")

def ban_guild_member_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildMemberChange]:
    return Case.retry(failure, after_seconds)

setattr(ban_guild_member_retry, '__module__', "dex_connectors.discord.discordmock")

def ban_guild_member_default() -> Case[GuildMemberChange]:
    return Case.branch_result(BANNED, GuildMemberChange(guild_id='200000000000000001', user_id='400000000000000001'))

setattr(ban_guild_member_default, '__module__', "dex_connectors.discord.discordmock")

def kick_guild_member_kicked(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(KICKED, value, failure)

setattr(kick_guild_member_kicked, '__module__', "dex_connectors.discord.discordmock")

def kick_guild_member_not_found(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(kick_guild_member_not_found, '__module__', "dex_connectors.discord.discordmock")

def kick_guild_member_provider_rejected(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(kick_guild_member_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def kick_guild_member_defect(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(kick_guild_member_defect, '__module__', "dex_connectors.discord.discordmock")

def kick_guild_member_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildMemberChange]:
    return Case.retry(failure, after_seconds)

setattr(kick_guild_member_retry, '__module__', "dex_connectors.discord.discordmock")

def kick_guild_member_default() -> Case[GuildMemberChange]:
    return Case.branch_result(KICKED, GuildMemberChange(guild_id='200000000000000001', user_id='400000000000000001'))

setattr(kick_guild_member_default, '__module__', "dex_connectors.discord.discordmock")

def add_guild_member_role_added(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_guild_member_role_added, '__module__', "dex_connectors.discord.discordmock")

def add_guild_member_role_not_found(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(add_guild_member_role_not_found, '__module__', "dex_connectors.discord.discordmock")

def add_guild_member_role_provider_rejected(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_guild_member_role_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def add_guild_member_role_defect(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_guild_member_role_defect, '__module__', "dex_connectors.discord.discordmock")

def add_guild_member_role_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildMemberChange]:
    return Case.retry(failure, after_seconds)

setattr(add_guild_member_role_retry, '__module__', "dex_connectors.discord.discordmock")

def add_guild_member_role_default() -> Case[GuildMemberChange]:
    return Case.branch_result(ADDED, GuildMemberChange(guild_id='200000000000000001', user_id='400000000000000001', role_id='500000000000000001'))

setattr(add_guild_member_role_default, '__module__', "dex_connectors.discord.discordmock")

def remove_guild_member_role_removed(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_guild_member_role_removed, '__module__', "dex_connectors.discord.discordmock")

def remove_guild_member_role_not_found(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(remove_guild_member_role_not_found, '__module__', "dex_connectors.discord.discordmock")

def remove_guild_member_role_provider_rejected(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_guild_member_role_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def remove_guild_member_role_defect(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_guild_member_role_defect, '__module__', "dex_connectors.discord.discordmock")

def remove_guild_member_role_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildMemberChange]:
    return Case.retry(failure, after_seconds)

setattr(remove_guild_member_role_retry, '__module__', "dex_connectors.discord.discordmock")

def remove_guild_member_role_default() -> Case[GuildMemberChange]:
    return Case.branch_result(REMOVED, GuildMemberChange(guild_id='200000000000000001', user_id='400000000000000001', role_id='500000000000000001'))

setattr(remove_guild_member_role_default, '__module__', "dex_connectors.discord.discordmock")

def timeout_guild_member_timed_out(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(TIMED_OUT, value, failure)

setattr(timeout_guild_member_timed_out, '__module__', "dex_connectors.discord.discordmock")

def timeout_guild_member_not_found(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(timeout_guild_member_not_found, '__module__', "dex_connectors.discord.discordmock")

def timeout_guild_member_provider_rejected(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(timeout_guild_member_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def timeout_guild_member_defect(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(timeout_guild_member_defect, '__module__', "dex_connectors.discord.discordmock")

def timeout_guild_member_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildMemberChange]:
    return Case.retry(failure, after_seconds)

setattr(timeout_guild_member_retry, '__module__', "dex_connectors.discord.discordmock")

def timeout_guild_member_default() -> Case[GuildMemberChange]:
    return Case.branch_result(TIMED_OUT, GuildMemberChange(guild_id='200000000000000001', user_id='400000000000000001', timeout_until='2026-11-18T12:00:00Z'))

setattr(timeout_guild_member_default, '__module__', "dex_connectors.discord.discordmock")

def unban_guild_member_unbanned(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(UNBANNED, value, failure)

setattr(unban_guild_member_unbanned, '__module__', "dex_connectors.discord.discordmock")

def unban_guild_member_not_found(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(unban_guild_member_not_found, '__module__', "dex_connectors.discord.discordmock")

def unban_guild_member_provider_rejected(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unban_guild_member_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def unban_guild_member_defect(value: GuildMemberChange, failure: Failure | None = None) -> Case[GuildMemberChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unban_guild_member_defect, '__module__', "dex_connectors.discord.discordmock")

def unban_guild_member_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildMemberChange]:
    return Case.retry(failure, after_seconds)

setattr(unban_guild_member_retry, '__module__', "dex_connectors.discord.discordmock")

def unban_guild_member_default() -> Case[GuildMemberChange]:
    return Case.branch_result(UNBANNED, GuildMemberChange(guild_id='200000000000000001', user_id='400000000000000001'))

setattr(unban_guild_member_default, '__module__', "dex_connectors.discord.discordmock")

def list_guild_channels_listed(value: GuildChannels, failure: Failure | None = None) -> Case[GuildChannels]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_guild_channels_listed, '__module__', "dex_connectors.discord.discordmock")

def list_guild_channels_not_found(value: GuildChannels, failure: Failure | None = None) -> Case[GuildChannels]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_guild_channels_not_found, '__module__', "dex_connectors.discord.discordmock")

def list_guild_channels_provider_rejected(value: GuildChannels, failure: Failure | None = None) -> Case[GuildChannels]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_guild_channels_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def list_guild_channels_invalid_response(value: GuildChannels, failure: Failure | None = None) -> Case[GuildChannels]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_guild_channels_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def list_guild_channels_defect(value: GuildChannels, failure: Failure | None = None) -> Case[GuildChannels]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_guild_channels_defect, '__module__', "dex_connectors.discord.discordmock")

def list_guild_channels_retry(failure: Failure, after_seconds: float = 0) -> Case[GuildChannels]:
    return Case.retry(failure, after_seconds)

setattr(list_guild_channels_retry, '__module__', "dex_connectors.discord.discordmock")

def list_guild_channels_announcement_channels() -> Case[GuildChannels]:
    return Case.branch_result(LISTED, GuildChannels(channels=(Channel(id='100000000000000003', type=0, guild_id='200000000000000001', name='dex-updates', topic='Dex updates'),)))

setattr(list_guild_channels_announcement_channels, '__module__', "dex_connectors.discord.discordmock")

def create_guild_channel_created(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_guild_channel_created, '__module__', "dex_connectors.discord.discordmock")

def create_guild_channel_provider_rejected(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_guild_channel_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def create_guild_channel_uncertain(value: Channel, failure: Failure) -> Case[Channel]:
    return Case.uncertain(value, failure)

setattr(create_guild_channel_uncertain, '__module__', "dex_connectors.discord.discordmock")

def create_guild_channel_defect(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_guild_channel_defect, '__module__', "dex_connectors.discord.discordmock")

def create_guild_channel_retry(failure: Failure, after_seconds: float = 0) -> Case[Channel]:
    return Case.retry(failure, after_seconds)

setattr(create_guild_channel_retry, '__module__', "dex_connectors.discord.discordmock")

def create_guild_channel_created_text_channel() -> Case[Channel]:
    return Case.branch_result(CREATED, Channel(id='100000000000000003', type=0, guild_id='200000000000000001', name='dex-updates', topic='Dex updates'))

setattr(create_guild_channel_created_text_channel, '__module__', "dex_connectors.discord.discordmock")

def update_channel_updated(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_channel_updated, '__module__', "dex_connectors.discord.discordmock")

def update_channel_not_found(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_channel_not_found, '__module__', "dex_connectors.discord.discordmock")

def update_channel_provider_rejected(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_channel_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def update_channel_invalid_response(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_channel_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def update_channel_defect(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_channel_defect, '__module__', "dex_connectors.discord.discordmock")

def update_channel_retry(failure: Failure, after_seconds: float = 0) -> Case[Channel]:
    return Case.retry(failure, after_seconds)

setattr(update_channel_retry, '__module__', "dex_connectors.discord.discordmock")

def update_channel_updated_text_channel() -> Case[Channel]:
    return Case.branch_result(UPDATED, Channel(id='100000000000000003', type=0, guild_id='200000000000000001', name='dex-updates', topic='Dex updates'))

setattr(update_channel_updated_text_channel, '__module__', "dex_connectors.discord.discordmock")

def delete_channel_deleted(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_channel_deleted, '__module__', "dex_connectors.discord.discordmock")

def delete_channel_not_found(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_channel_not_found, '__module__', "dex_connectors.discord.discordmock")

def delete_channel_provider_rejected(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_channel_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def delete_channel_invalid_response(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_channel_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def delete_channel_defect(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_channel_defect, '__module__', "dex_connectors.discord.discordmock")

def delete_channel_retry(failure: Failure, after_seconds: float = 0) -> Case[Channel]:
    return Case.retry(failure, after_seconds)

setattr(delete_channel_retry, '__module__', "dex_connectors.discord.discordmock")

def delete_channel_deleted_text_channel() -> Case[Channel]:
    return Case.branch_result(DELETED, Channel(id='100000000000000003', type=0, guild_id='200000000000000001', name='dex-updates', topic='Dex updates'))

setattr(delete_channel_deleted_text_channel, '__module__', "dex_connectors.discord.discordmock")

def get_message_found(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_message_found, '__module__', "dex_connectors.discord.discordmock")

def get_message_not_found(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_message_not_found, '__module__', "dex_connectors.discord.discordmock")

def get_message_provider_rejected(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_message_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def get_message_invalid_response(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_message_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def get_message_defect(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_message_defect, '__module__', "dex_connectors.discord.discordmock")

def get_message_retry(failure: Failure, after_seconds: float = 0) -> Case[Message]:
    return Case.retry(failure, after_seconds)

setattr(get_message_retry, '__module__', "dex_connectors.discord.discordmock")

def get_message_announcement_message() -> Case[Message]:
    return Case.branch_result(FOUND, Message(id='300000000000000001', channel_id='100000000000000001', author=MessageAuthor(id='400000000000000001', username='releasebot', is_bot=True), content='Release today @everyone', timestamp=datetime.fromisoformat("2026-10-26T12:00:00Z".replace('Z', '+00:00')), type=0))

setattr(get_message_announcement_message, '__module__', "dex_connectors.discord.discordmock")

def delete_message_deleted(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_message_deleted, '__module__', "dex_connectors.discord.discordmock")

def delete_message_not_found(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_message_not_found, '__module__', "dex_connectors.discord.discordmock")

def delete_message_provider_rejected(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_message_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def delete_message_defect(value: DeletedMessage, failure: Failure | None = None) -> Case[DeletedMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_message_defect, '__module__', "dex_connectors.discord.discordmock")

def delete_message_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedMessage]:
    return Case.retry(failure, after_seconds)

setattr(delete_message_retry, '__module__', "dex_connectors.discord.discordmock")

def delete_message_deleted_announcement() -> Case[DeletedMessage]:
    return Case.branch_result(DELETED, DeletedMessage(channel_id='100000000000000001', message_id='300000000000000001'))

setattr(delete_message_deleted_announcement, '__module__', "dex_connectors.discord.discordmock")

def get_channel_found(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_channel_found, '__module__', "dex_connectors.discord.discordmock")

def get_channel_not_found(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_channel_not_found, '__module__', "dex_connectors.discord.discordmock")

def get_channel_provider_rejected(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_channel_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def get_channel_invalid_response(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_channel_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def get_channel_defect(value: Channel, failure: Failure | None = None) -> Case[Channel]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_channel_defect, '__module__', "dex_connectors.discord.discordmock")

def get_channel_retry(failure: Failure, after_seconds: float = 0) -> Case[Channel]:
    return Case.retry(failure, after_seconds)

setattr(get_channel_retry, '__module__', "dex_connectors.discord.discordmock")

def get_channel_announcement_channel() -> Case[Channel]:
    return Case.branch_result(FOUND, Channel(id='100000000000000001', type=0, guild_id='200000000000000001', name='announcements', topic='Release news'))

setattr(get_channel_announcement_channel, '__module__', "dex_connectors.discord.discordmock")

def get_channel_unknown_channel() -> Case[Channel]:
    return Case.branch_result(NOT_FOUND, Channel(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getChannel", "Discord found no such channel."))

setattr(get_channel_unknown_channel, '__module__', "dex_connectors.discord.discordmock")

def get_channel_inaccessible_channel() -> Case[Channel]:
    return Case.branch_result(PROVIDER_REJECTED, Channel(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getChannel", "Discord denied access to the channel."))

setattr(get_channel_inaccessible_channel, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_listed(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_channel_messages_listed, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_not_found(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_channel_messages_not_found, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_provider_rejected(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_channel_messages_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_invalid_response(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_channel_messages_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_defect(value: MessagePage, failure: Failure | None = None) -> Case[MessagePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_channel_messages_defect, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_retry(failure: Failure, after_seconds: float = 0) -> Case[MessagePage]:
    return Case.retry(failure, after_seconds)

setattr(list_channel_messages_retry, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_announcement_read_back() -> Case[MessagePage]:
    return Case.branch_result(LISTED, MessagePage(messages=(Message(id='300000000000000002', channel_id='100000000000000001', author=MessageAuthor(id='400000000000000002', username='teammate', is_bot=False), content='Thanks for the announcement!', timestamp=datetime.fromisoformat("2026-10-26T12:01:00Z".replace('Z', '+00:00')), type=0), Message(id='300000000000000001', channel_id='100000000000000001', author=MessageAuthor(id='400000000000000001', username='releasebot', is_bot=True), content='Release today @everyone', timestamp=datetime.fromisoformat("2026-10-26T12:00:00Z".replace('Z', '+00:00')), type=0)), oldest_message_id='300000000000000001', is_full=False))

setattr(list_channel_messages_announcement_read_back, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_unknown_channel() -> Case[MessagePage]:
    return Case.branch_result(NOT_FOUND, MessagePage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listChannelMessages", "Discord found no such channel."))

setattr(list_channel_messages_unknown_channel, '__module__', "dex_connectors.discord.discordmock")

def list_channel_messages_missing_read_permission() -> Case[MessagePage]:
    return Case.branch_result(PROVIDER_REJECTED, MessagePage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listChannelMessages", "Discord denied message history access."))

setattr(list_channel_messages_missing_read_permission, '__module__', "dex_connectors.discord.discordmock")

def create_message_created(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_message_created, '__module__', "dex_connectors.discord.discordmock")

def create_message_not_found(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_message_not_found, '__module__', "dex_connectors.discord.discordmock")

def create_message_provider_rejected(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_message_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def create_message_invalid_response(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_message_invalid_response, '__module__', "dex_connectors.discord.discordmock")

def create_message_uncertain(value: Message, failure: Failure) -> Case[Message]:
    return Case.uncertain(value, failure)

setattr(create_message_uncertain, '__module__', "dex_connectors.discord.discordmock")

def create_message_defect(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_message_defect, '__module__', "dex_connectors.discord.discordmock")

def create_message_retry(failure: Failure, after_seconds: float = 0) -> Case[Message]:
    return Case.retry(failure, after_seconds)

setattr(create_message_retry, '__module__', "dex_connectors.discord.discordmock")

def create_message_release_announcement() -> Case[Message]:
    return Case.branch_result(CREATED, Message(id='300000000000000001', channel_id='100000000000000001', author=MessageAuthor(id='400000000000000001', username='releasebot', is_bot=True), content='Release today @everyone', timestamp=datetime.fromisoformat("2026-10-26T12:00:00Z".replace('Z', '+00:00')), type=0))

setattr(create_message_release_announcement, '__module__', "dex_connectors.discord.discordmock")

def create_message_unknown_channel() -> Case[Message]:
    return Case.branch_result(NOT_FOUND, Message(author=MessageAuthor()), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "createMessage", "Discord found no such channel."))

setattr(create_message_unknown_channel, '__module__', "dex_connectors.discord.discordmock")

def create_message_missing_send_permission() -> Case[Message]:
    return Case.branch_result(PROVIDER_REJECTED, Message(author=MessageAuthor()), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "createMessage", "Discord denied message creation."))

setattr(create_message_missing_send_permission, '__module__', "dex_connectors.discord.discordmock")

def create_message_message_outcome_unknown() -> Case[Message]:
    return Case.uncertain(Message(author=MessageAuthor()), Failure(FailureKind.TRANSPORT, CONNECTOR_ID, "createMessage", "The connection closed before Discord confirmed the message."))

setattr(create_message_message_outcome_unknown, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_added(value: AddedReaction, failure: Failure | None = None) -> Case[AddedReaction]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_reaction_added, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_not_found(value: AddedReaction, failure: Failure | None = None) -> Case[AddedReaction]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(add_reaction_not_found, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_provider_rejected(value: AddedReaction, failure: Failure | None = None) -> Case[AddedReaction]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_reaction_provider_rejected, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_defect(value: AddedReaction, failure: Failure | None = None) -> Case[AddedReaction]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_reaction_defect, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_retry(failure: Failure, after_seconds: float = 0) -> Case[AddedReaction]:
    return Case.retry(failure, after_seconds)

setattr(add_reaction_retry, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_announcement_reaction() -> Case[AddedReaction]:
    return Case.branch_result(ADDED, AddedReaction(channel_id='100000000000000001', message_id='300000000000000001', emoji='📣'))

setattr(add_reaction_announcement_reaction, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_unknown_message() -> Case[AddedReaction]:
    return Case.branch_result(NOT_FOUND, AddedReaction(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "addReaction", "Discord found no such message."))

setattr(add_reaction_unknown_message, '__module__', "dex_connectors.discord.discordmock")

def add_reaction_missing_reaction_permission() -> Case[AddedReaction]:
    return Case.branch_result(PROVIDER_REJECTED, AddedReaction(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "addReaction", "Discord denied the reaction."))

setattr(add_reaction_missing_reaction_permission, '__module__', "dex_connectors.discord.discordmock")


class Mock:

    def __init__(self, connection_name: str = "discord") -> None:
        self.list_guild_members_script: Query[ListGuildMembersInput, GuildMemberPage] = Query(LIST_GUILD_MEMBERS_DEFINITION)
        self.list_guild_members_script.default(list_guild_members_default())
        self.ban_guild_member_script: Mutation[BanGuildMemberInput, GuildMemberChange] = Mutation(BAN_GUILD_MEMBER_DEFINITION)
        self.ban_guild_member_script.default(ban_guild_member_default())
        self.kick_guild_member_script: Mutation[KickGuildMemberInput, GuildMemberChange] = Mutation(KICK_GUILD_MEMBER_DEFINITION)
        self.kick_guild_member_script.default(kick_guild_member_default())
        self.add_guild_member_role_script: Mutation[GuildMemberRoleInput, GuildMemberChange] = Mutation(ADD_GUILD_MEMBER_ROLE_DEFINITION)
        self.add_guild_member_role_script.default(add_guild_member_role_default())
        self.remove_guild_member_role_script: Mutation[GuildMemberRoleInput, GuildMemberChange] = Mutation(REMOVE_GUILD_MEMBER_ROLE_DEFINITION)
        self.remove_guild_member_role_script.default(remove_guild_member_role_default())
        self.timeout_guild_member_script: Mutation[TimeoutGuildMemberInput, GuildMemberChange] = Mutation(TIMEOUT_GUILD_MEMBER_DEFINITION)
        self.timeout_guild_member_script.default(timeout_guild_member_default())
        self.unban_guild_member_script: Mutation[UnbanGuildMemberInput, GuildMemberChange] = Mutation(UNBAN_GUILD_MEMBER_DEFINITION)
        self.unban_guild_member_script.default(unban_guild_member_default())
        self.list_guild_channels_script: Query[ListGuildChannelsInput, GuildChannels] = Query(LIST_GUILD_CHANNELS_DEFINITION)
        self.list_guild_channels_script.default(list_guild_channels_announcement_channels())
        self.create_guild_channel_script: Mutation[CreateGuildChannelInput, Channel] = Mutation(CREATE_GUILD_CHANNEL_DEFINITION)
        self.create_guild_channel_script.default(create_guild_channel_created_text_channel())
        self.update_channel_script: Mutation[UpdateChannelInput, Channel] = Mutation(UPDATE_CHANNEL_DEFINITION)
        self.update_channel_script.default(update_channel_updated_text_channel())
        self.delete_channel_script: Mutation[DeleteChannelInput, Channel] = Mutation(DELETE_CHANNEL_DEFINITION)
        self.delete_channel_script.default(delete_channel_deleted_text_channel())
        self.get_message_script: Query[GetMessageInput, Message] = Query(GET_MESSAGE_DEFINITION)
        self.get_message_script.default(get_message_announcement_message())
        self.delete_message_script: Mutation[DeleteMessageInput, DeletedMessage] = Mutation(DELETE_MESSAGE_DEFINITION)
        self.delete_message_script.default(delete_message_deleted_announcement())
        self.get_channel_script: Query[GetChannelInput, Channel] = Query(GET_CHANNEL_DEFINITION)
        self.get_channel_script.default(get_channel_announcement_channel())
        self.list_channel_messages_script: Query[ListChannelMessagesInput, MessagePage] = Query(LIST_CHANNEL_MESSAGES_DEFINITION)
        self.list_channel_messages_script.default(list_channel_messages_announcement_read_back())
        self.create_message_script: Mutation[CreateMessageInput, Message] = Mutation(CREATE_MESSAGE_DEFINITION)
        self.create_message_script.default(create_message_release_announcement())
        self.add_reaction_script: Mutation[AddReactionInput, AddedReaction] = Mutation(ADD_REACTION_DEFINITION)
        self.add_reaction_script.default(add_reaction_announcement_reaction())
        self._connection = new_connection_with_operations(
            list_guild_members=self.list_guild_members_script,
            ban_guild_member=self.ban_guild_member_script,
            kick_guild_member=self.kick_guild_member_script,
            add_guild_member_role=self.add_guild_member_role_script,
            remove_guild_member_role=self.remove_guild_member_role_script,
            timeout_guild_member=self.timeout_guild_member_script,
            unban_guild_member=self.unban_guild_member_script,
            list_guild_channels=self.list_guild_channels_script,
            create_guild_channel=self.create_guild_channel_script,
            update_channel=self.update_channel_script,
            delete_channel=self.delete_channel_script,
            get_message=self.get_message_script,
            delete_message=self.delete_message_script,
            get_channel=self.get_channel_script,
            list_channel_messages=self.list_channel_messages_script,
            create_message=self.create_message_script,
            add_reaction=self.add_reaction_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.discord.discordmock")

__all__ = [
    "Mock",
    "list_guild_members_listed",
    "list_guild_members_not_found",
    "list_guild_members_provider_rejected",
    "list_guild_members_invalid_response",
    "list_guild_members_defect",
    "list_guild_members_retry",
    "list_guild_members_default",
    "ban_guild_member_banned",
    "ban_guild_member_not_found",
    "ban_guild_member_provider_rejected",
    "ban_guild_member_defect",
    "ban_guild_member_retry",
    "ban_guild_member_default",
    "kick_guild_member_kicked",
    "kick_guild_member_not_found",
    "kick_guild_member_provider_rejected",
    "kick_guild_member_defect",
    "kick_guild_member_retry",
    "kick_guild_member_default",
    "add_guild_member_role_added",
    "add_guild_member_role_not_found",
    "add_guild_member_role_provider_rejected",
    "add_guild_member_role_defect",
    "add_guild_member_role_retry",
    "add_guild_member_role_default",
    "remove_guild_member_role_removed",
    "remove_guild_member_role_not_found",
    "remove_guild_member_role_provider_rejected",
    "remove_guild_member_role_defect",
    "remove_guild_member_role_retry",
    "remove_guild_member_role_default",
    "timeout_guild_member_timed_out",
    "timeout_guild_member_not_found",
    "timeout_guild_member_provider_rejected",
    "timeout_guild_member_defect",
    "timeout_guild_member_retry",
    "timeout_guild_member_default",
    "unban_guild_member_unbanned",
    "unban_guild_member_not_found",
    "unban_guild_member_provider_rejected",
    "unban_guild_member_defect",
    "unban_guild_member_retry",
    "unban_guild_member_default",
    "list_guild_channels_listed",
    "list_guild_channels_not_found",
    "list_guild_channels_provider_rejected",
    "list_guild_channels_invalid_response",
    "list_guild_channels_defect",
    "list_guild_channels_retry",
    "list_guild_channels_announcement_channels",
    "create_guild_channel_created",
    "create_guild_channel_provider_rejected",
    "create_guild_channel_uncertain",
    "create_guild_channel_defect",
    "create_guild_channel_retry",
    "create_guild_channel_created_text_channel",
    "update_channel_updated",
    "update_channel_not_found",
    "update_channel_provider_rejected",
    "update_channel_invalid_response",
    "update_channel_defect",
    "update_channel_retry",
    "update_channel_updated_text_channel",
    "delete_channel_deleted",
    "delete_channel_not_found",
    "delete_channel_provider_rejected",
    "delete_channel_invalid_response",
    "delete_channel_defect",
    "delete_channel_retry",
    "delete_channel_deleted_text_channel",
    "get_message_found",
    "get_message_not_found",
    "get_message_provider_rejected",
    "get_message_invalid_response",
    "get_message_defect",
    "get_message_retry",
    "get_message_announcement_message",
    "delete_message_deleted",
    "delete_message_not_found",
    "delete_message_provider_rejected",
    "delete_message_defect",
    "delete_message_retry",
    "delete_message_deleted_announcement",
    "get_channel_found",
    "get_channel_not_found",
    "get_channel_provider_rejected",
    "get_channel_invalid_response",
    "get_channel_defect",
    "get_channel_retry",
    "get_channel_announcement_channel",
    "get_channel_unknown_channel",
    "get_channel_inaccessible_channel",
    "list_channel_messages_listed",
    "list_channel_messages_not_found",
    "list_channel_messages_provider_rejected",
    "list_channel_messages_invalid_response",
    "list_channel_messages_defect",
    "list_channel_messages_retry",
    "list_channel_messages_announcement_read_back",
    "list_channel_messages_unknown_channel",
    "list_channel_messages_missing_read_permission",
    "create_message_created",
    "create_message_not_found",
    "create_message_provider_rejected",
    "create_message_invalid_response",
    "create_message_uncertain",
    "create_message_defect",
    "create_message_retry",
    "create_message_release_announcement",
    "create_message_unknown_channel",
    "create_message_missing_send_permission",
    "create_message_message_outcome_unknown",
    "add_reaction_added",
    "add_reaction_not_found",
    "add_reaction_provider_rejected",
    "add_reaction_defect",
    "add_reaction_retry",
    "add_reaction_announcement_reaction",
    "add_reaction_unknown_message",
    "add_reaction_missing_reaction_permission",
]
