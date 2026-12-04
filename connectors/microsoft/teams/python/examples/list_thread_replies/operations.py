# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Teams read and write Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.microsoft_teams import (
    Channel,
    Chat,
    Connection,
    GetChannelInput,
    GetChannelMessageInput,
    GetChatInput,
    ListChannelMessagesInput,
    ListChannelMessagesOutput,
    ListChannelsInput,
    ListChannelsOutput,
    ListChatsInput,
    ListChatsOutput,
    Message,
    new_get_channel_message_step,
    new_get_channel_step,
    new_get_chat_step,
    new_list_channel_messages_step,
    new_list_channels_step,
    new_list_chats_step,
)

CONNECTION_NAME = "microsoft-teams-incident"


# dex:group group-id:microsoft-teams group-label:"Teams"
# dex:explanation text:"Return the listed result."
class _ListChannelsCompleted(dex.Step[QueryResult[ListChannelsOutput]]):
    def get_step_type(self) -> str:
        return "TeamsListChannelsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListChannelsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListChannelsFlow(dex.Flow[ListChannelsInput]):
    """Read the visible channels of a team."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListChannelsCompleted()
        self._operation = new_list_channels_step(
            step_type="TeamsListChannels",
            step_input_type=ListChannelsInput,
            annotations={
                "groupId": "microsoft-teams",
                "groupLabel": "Teams",
                "explanation": "Read the visible channels of a team.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamsListChannelsPython"

    def get_steps(self) -> dex.StepList[ListChannelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-teams group-label:"Teams"
# dex:explanation text:"Return the found result."
class _GetChannelCompleted(dex.Step[QueryResult[Channel]]):
    def get_step_type(self) -> str:
        return "TeamsGetChannelCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Channel]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetChannelFlow(dex.Flow[GetChannelInput]):
    """Read channel metadata by Graph ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetChannelCompleted()
        self._operation = new_get_channel_step(
            step_type="TeamsGetChannel",
            step_input_type=GetChannelInput,
            annotations={
                "groupId": "microsoft-teams",
                "groupLabel": "Teams",
                "explanation": "Read channel metadata by Graph ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamsGetChannelPython"

    def get_steps(self) -> dex.StepList[GetChannelInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-teams group-label:"Teams"
# dex:explanation text:"Return the listed result."
class _ListChannelMessagesCompleted(dex.Step[QueryResult[ListChannelMessagesOutput]]):
    def get_step_type(self) -> str:
        return "TeamsListChannelMessagesCompleted"

    def execute(
        self, context: dex.Context, input: QueryResult[ListChannelMessagesOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListChannelMessagesFlow(dex.Flow[ListChannelMessagesInput]):
    """Read a page of root channel messages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListChannelMessagesCompleted()
        self._operation = new_list_channel_messages_step(
            step_type="TeamsListChannelMessages",
            step_input_type=ListChannelMessagesInput,
            annotations={
                "groupId": "microsoft-teams",
                "groupLabel": "Teams",
                "explanation": "Read a page of root channel messages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamsListChannelMessagesPython"

    def get_steps(self) -> dex.StepList[ListChannelMessagesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-teams group-label:"Teams"
# dex:explanation text:"Return the found result."
class _GetChannelMessageCompleted(dex.Step[QueryResult[Message]]):
    def get_step_type(self) -> str:
        return "TeamsGetChannelMessageCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Message]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetChannelMessageFlow(dex.Flow[GetChannelMessageInput]):
    """Read a root channel message by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetChannelMessageCompleted()
        self._operation = new_get_channel_message_step(
            step_type="TeamsGetChannelMessage",
            step_input_type=GetChannelMessageInput,
            annotations={
                "groupId": "microsoft-teams",
                "groupLabel": "Teams",
                "explanation": "Read a root channel message by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamsGetChannelMessagePython"

    def get_steps(self) -> dex.StepList[GetChannelMessageInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-teams group-label:"Teams"
# dex:explanation text:"Return the listed result."
class _ListChatsCompleted(dex.Step[QueryResult[ListChatsOutput]]):
    def get_step_type(self) -> str:
        return "TeamsListChatsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListChatsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListChatsFlow(dex.Flow[ListChatsInput]):
    """Read chat metadata for the signed-in user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListChatsCompleted()
        self._operation = new_list_chats_step(
            step_type="TeamsListChats",
            step_input_type=ListChatsInput,
            annotations={
                "groupId": "microsoft-teams",
                "groupLabel": "Teams",
                "explanation": "Read chat metadata for the signed-in user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamsListChatsPython"

    def get_steps(self) -> dex.StepList[ListChatsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:microsoft-teams group-label:"Teams"
# dex:explanation text:"Return the found result."
class _GetChatCompleted(dex.Step[QueryResult[Chat]]):
    def get_step_type(self) -> str:
        return "TeamsGetChatCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Chat]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetChatFlow(dex.Flow[GetChatInput]):
    """Read chat metadata by Graph ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetChatCompleted()
        self._operation = new_get_chat_step(
            step_type="TeamsGetChat",
            step_input_type=GetChatInput,
            annotations={
                "groupId": "microsoft-teams",
                "groupLabel": "Teams",
                "explanation": "Read chat metadata by Graph ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamsGetChatPython"

    def get_steps(self) -> dex.StepList[GetChatInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
