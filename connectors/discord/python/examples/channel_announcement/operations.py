# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Discord issue, release, repository, and project Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.discord import (
    BanGuildMemberInput,
    Channel,
    Connection,
    CreateGuildChannelInput,
    DeleteChannelInput,
    DeletedMessage,
    DeleteMessageInput,
    GetMessageInput,
    GuildChannels,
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
    new_add_guild_member_role_step,
    new_ban_guild_member_step,
    new_create_guild_channel_step,
    new_delete_channel_step,
    new_delete_message_step,
    new_get_message_step,
    new_kick_guild_member_step,
    new_list_guild_channels_step,
    new_list_guild_members_step,
    new_remove_guild_member_role_step,
    new_timeout_guild_member_step,
    new_unban_guild_member_step,
    new_update_channel_step,
)

CONNECTION_NAME = "discord-announcements"


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the listed result."
class _ListGuildMembersCompleted(dex.Step[QueryResult[GuildMemberPage]]):
    def get_step_type(self) -> str:
        return "DiscordListGuildMembersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[GuildMemberPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListGuildMembersFlow(dex.Flow[ListGuildMembersInput]):
    """List one bounded page of server members."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListGuildMembersCompleted()
        self._operation = new_list_guild_members_step(
            step_type="DiscordListGuildMembers",
            step_input_type=ListGuildMembersInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "List one bounded page of server members.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordListGuildMembersPython"

    def get_steps(self) -> dex.StepList[ListGuildMembersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the banned result."
class _BanGuildMemberCompleted(dex.Step[MutationResult[GuildMemberChange]]):
    def get_step_type(self) -> str:
        return "DiscordBanGuildMemberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[GuildMemberChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class BanGuildMemberFlow(dex.Flow[BanGuildMemberInput]):
    """Ban one server member without deleting prior messages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _BanGuildMemberCompleted()
        self._operation = new_ban_guild_member_step(
            step_type="DiscordBanGuildMember",
            step_input_type=BanGuildMemberInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Ban one server member without deleting prior messages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            banned=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordBanGuildMemberPython"

    def get_steps(self) -> dex.StepList[BanGuildMemberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the kicked result."
class _KickGuildMemberCompleted(dex.Step[MutationResult[GuildMemberChange]]):
    def get_step_type(self) -> str:
        return "DiscordKickGuildMemberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[GuildMemberChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class KickGuildMemberFlow(dex.Flow[KickGuildMemberInput]):
    """Remove one member from a server."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _KickGuildMemberCompleted()
        self._operation = new_kick_guild_member_step(
            step_type="DiscordKickGuildMember",
            step_input_type=KickGuildMemberInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Remove one member from a server.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            kicked=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordKickGuildMemberPython"

    def get_steps(self) -> dex.StepList[KickGuildMemberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the added result."
class _AddGuildMemberRoleCompleted(dex.Step[MutationResult[GuildMemberChange]]):
    def get_step_type(self) -> str:
        return "DiscordAddGuildMemberRoleCompleted"

    def execute(self, context: dex.Context, input: MutationResult[GuildMemberChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddGuildMemberRoleFlow(dex.Flow[GuildMemberRoleInput]):
    """Add one role to a server member."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddGuildMemberRoleCompleted()
        self._operation = new_add_guild_member_role_step(
            step_type="DiscordAddGuildMemberRole",
            step_input_type=GuildMemberRoleInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Add one role to a server member.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordAddGuildMemberRolePython"

    def get_steps(self) -> dex.StepList[GuildMemberRoleInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the removed result."
class _RemoveGuildMemberRoleCompleted(dex.Step[MutationResult[GuildMemberChange]]):
    def get_step_type(self) -> str:
        return "DiscordRemoveGuildMemberRoleCompleted"

    def execute(self, context: dex.Context, input: MutationResult[GuildMemberChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveGuildMemberRoleFlow(dex.Flow[GuildMemberRoleInput]):
    """Remove one role from a server member."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveGuildMemberRoleCompleted()
        self._operation = new_remove_guild_member_role_step(
            step_type="DiscordRemoveGuildMemberRole",
            step_input_type=GuildMemberRoleInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Remove one role from a server member.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordRemoveGuildMemberRolePython"

    def get_steps(self) -> dex.StepList[GuildMemberRoleInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the timedOut result."
class _TimeoutGuildMemberCompleted(dex.Step[MutationResult[GuildMemberChange]]):
    def get_step_type(self) -> str:
        return "DiscordTimeoutGuildMemberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[GuildMemberChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TimeoutGuildMemberFlow(dex.Flow[TimeoutGuildMemberInput]):
    """Set one member's absolute communication timeout."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TimeoutGuildMemberCompleted()
        self._operation = new_timeout_guild_member_step(
            step_type="DiscordTimeoutGuildMember",
            step_input_type=TimeoutGuildMemberInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Set one member's absolute communication timeout.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            timed_out=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordTimeoutGuildMemberPython"

    def get_steps(self) -> dex.StepList[TimeoutGuildMemberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the unbanned result."
class _UnbanGuildMemberCompleted(dex.Step[MutationResult[GuildMemberChange]]):
    def get_step_type(self) -> str:
        return "DiscordUnbanGuildMemberCompleted"

    def execute(self, context: dex.Context, input: MutationResult[GuildMemberChange]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnbanGuildMemberFlow(dex.Flow[UnbanGuildMemberInput]):
    """Remove one user's server ban."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnbanGuildMemberCompleted()
        self._operation = new_unban_guild_member_step(
            step_type="DiscordUnbanGuildMember",
            step_input_type=UnbanGuildMemberInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Remove one user's server ban.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            unbanned=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordUnbanGuildMemberPython"

    def get_steps(self) -> dex.StepList[UnbanGuildMemberInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the listed result."
class _ListGuildChannelsCompleted(dex.Step[QueryResult[GuildChannels]]):
    def get_step_type(self) -> str:
        return "DiscordListGuildChannelsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[GuildChannels]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListGuildChannelsFlow(dex.Flow[ListGuildChannelsInput]):
    """List visible channels in one Discord server, excluding threads."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListGuildChannelsCompleted()
        self._operation = new_list_guild_channels_step(
            step_type="DiscordListGuildChannels",
            step_input_type=ListGuildChannelsInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "List visible channels in one Discord server, excluding threads.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordListGuildChannelsPython"

    def get_steps(self) -> dex.StepList[ListGuildChannelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the created result."
class _CreateGuildChannelCompleted(dex.Step[MutationResult[Channel]]):
    def get_step_type(self) -> str:
        return "DiscordCreateGuildChannelCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Channel]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateGuildChannelFlow(dex.Flow[CreateGuildChannelInput]):
    """Create one server text channel with bounded repeat sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateGuildChannelCompleted()
        self._operation = new_create_guild_channel_step(
            step_type="DiscordCreateGuildChannel",
            step_input_type=CreateGuildChannelInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Create one server text channel with bounded repeat sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordCreateGuildChannelPython"

    def get_steps(self) -> dex.StepList[CreateGuildChannelInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the provider result."
class _UpdateChannelCompleted(dex.Step[MutationResult[Channel]]):
    def get_step_type(self) -> str:
        return "DiscordUpdateChannelCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Channel]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateChannelFlow(dex.Flow[UpdateChannelInput]):
    """Replace the name or topic of one guild channel."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateChannelCompleted()
        self._operation = new_update_channel_step(
            step_type="DiscordUpdateChannel",
            step_input_type=UpdateChannelInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Replace the name or topic of one guild channel.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordUpdateChannelPython"

    def get_steps(self) -> dex.StepList[UpdateChannelInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the deleted result."
class _DeleteChannelCompleted(dex.Step[MutationResult[Channel]]):
    def get_step_type(self) -> str:
        return "DiscordDeleteChannelCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Channel]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteChannelFlow(dex.Flow[DeleteChannelInput]):
    """Delete one guild channel by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteChannelCompleted()
        self._operation = new_delete_channel_step(
            step_type="DiscordDeleteChannel",
            step_input_type=DeleteChannelInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Delete one guild channel by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordDeleteChannelPython"

    def get_steps(self) -> dex.StepList[DeleteChannelInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the found result."
class _GetMessageCompleted(dex.Step[QueryResult[Message]]):
    def get_step_type(self) -> str:
        return "DiscordGetMessageCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Message]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetMessageFlow(dex.Flow[GetMessageInput]):
    """Read one message in a channel by its snowflake ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetMessageCompleted()
        self._operation = new_get_message_step(
            step_type="DiscordGetMessage",
            step_input_type=GetMessageInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Read one message in a channel by its snowflake ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordGetMessagePython"

    def get_steps(self) -> dex.StepList[GetMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:discord group-label:"Discord"
# dex:explanation text:"Return the deleted result."
class _DeleteMessageCompleted(dex.Step[MutationResult[DeletedMessage]]):
    def get_step_type(self) -> str:
        return "DiscordDeleteMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteMessageFlow(dex.Flow[DeleteMessageInput]):
    """Delete one message the bot sent or has permission to manage."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteMessageCompleted()
        self._operation = new_delete_message_step(
            step_type="DiscordDeleteMessage",
            step_input_type=DeleteMessageInput,
            annotations={
                "groupId": "discord",
                "groupLabel": "Discord",
                "explanation": "Delete one message the bot sent or has permission to manage.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DiscordDeleteMessagePython"

    def get_steps(self) -> dex.StepList[DeleteMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
