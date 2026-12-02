# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "discord"
PROVIDER = "discord"
LIST_GUILD_MEMBERS_OPERATION_ID = "listGuildMembers"
BAN_GUILD_MEMBER_OPERATION_ID = "banGuildMember"
KICK_GUILD_MEMBER_OPERATION_ID = "kickGuildMember"
ADD_GUILD_MEMBER_ROLE_OPERATION_ID = "addGuildMemberRole"
REMOVE_GUILD_MEMBER_ROLE_OPERATION_ID = "removeGuildMemberRole"
TIMEOUT_GUILD_MEMBER_OPERATION_ID = "timeoutGuildMember"
UNBAN_GUILD_MEMBER_OPERATION_ID = "unbanGuildMember"
LIST_GUILD_CHANNELS_OPERATION_ID = "listGuildChannels"
CREATE_GUILD_CHANNEL_OPERATION_ID = "createGuildChannel"
UPDATE_CHANNEL_OPERATION_ID = "updateChannel"
DELETE_CHANNEL_OPERATION_ID = "deleteChannel"
GET_MESSAGE_OPERATION_ID = "getMessage"
DELETE_MESSAGE_OPERATION_ID = "deleteMessage"
GET_CHANNEL_OPERATION_ID = "getChannel"
LIST_CHANNEL_MESSAGES_OPERATION_ID = "listChannelMessages"
CREATE_MESSAGE_OPERATION_ID = "createMessage"
ADD_REACTION_OPERATION_ID = "addReaction"
ADDED = "added"
BANNED = "banned"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
KICKED = "kicked"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
TIMED_OUT = "timedOut"
UNBANNED = "unbanned"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_GUILD_MEMBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_GUILD_MEMBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Discord returned one page of members.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server or target member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the member operation.", True),
        BranchDefinition(INVALID_RESPONSE, "Discord returned invalid or oversized member data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

BAN_GUILD_MEMBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, BAN_GUILD_MEMBER_OPERATION_ID),
    (
        BranchDefinition(BANNED, "Discord banned the member.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server or target member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the member operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

KICK_GUILD_MEMBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, KICK_GUILD_MEMBER_OPERATION_ID),
    (
        BranchDefinition(KICKED, "Discord removed the member.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server or target member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the member operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ADD_GUILD_MEMBER_ROLE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_GUILD_MEMBER_ROLE_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Discord added the role.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server or target member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the member operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_GUILD_MEMBER_ROLE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_GUILD_MEMBER_ROLE_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Discord removed the role.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server or target member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the member operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TIMEOUT_GUILD_MEMBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TIMEOUT_GUILD_MEMBER_OPERATION_ID),
    (
        BranchDefinition(TIMED_OUT, "Discord set the absolute timeout.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server or target member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the member operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNBAN_GUILD_MEMBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNBAN_GUILD_MEMBER_OPERATION_ID),
    (
        BranchDefinition(UNBANNED, "Discord removed the ban.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server or target member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the member operation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_GUILD_CHANNELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_GUILD_CHANNELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Discord returned the visible guild channels.", False),
        BranchDefinition(NOT_FOUND, "Discord found no server with that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied access to the server.", True),
        BranchDefinition(INVALID_RESPONSE, "Discord returned invalid or oversized channel data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_GUILD_CHANNEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_GUILD_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Discord created the channel and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied channel creation.", True),
        BranchDefinition(UNCERTAIN, "A channel may exist without a confirmed ID after bounded sends.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=2,
)

UPDATE_CHANNEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Discord returned the updated channel.", False),
        BranchDefinition(NOT_FOUND, "Discord found no channel with that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Discord returned invalid channel data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CHANNEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Discord returned the deleted channel.", False),
        BranchDefinition(NOT_FOUND, "Discord found no channel with that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied channel deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Discord returned invalid channel data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_MESSAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Discord returned the requested message.", False),
        BranchDefinition(NOT_FOUND, "Discord found no channel or message with those IDs.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied access to the message.", True),
        BranchDefinition(INVALID_RESPONSE, "Discord returned an invalid or oversized message response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Discord deleted the message.", False),
        BranchDefinition(NOT_FOUND, "Discord found no channel or message with those IDs.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord denied deletion of the message.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CHANNEL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The channel exists and the bot can view it.", False),
        BranchDefinition(NOT_FOUND, "Discord knows no channel with the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord conclusively rejected the read, such as a channel the bot cannot view or a rejected token.", True),
        BranchDefinition(INVALID_RESPONSE, "Discord returned an invalid or oversized channel response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CHANNEL_MESSAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CHANNEL_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Discord returned one bounded page of messages; the page may be empty.", False),
        BranchDefinition(NOT_FOUND, "Discord knows no channel with the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord conclusively rejected the listing, such as a missing Read Message History permission or a rejected token.", True),
        BranchDefinition(INVALID_RESPONSE, "Discord returned an invalid or oversized message page.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Discord created the message, or returned the message an earlier attempt created with the same nonce.", False),
        BranchDefinition(NOT_FOUND, "Discord knows no channel with the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord conclusively rejected the message, such as a missing Send Messages permission, invalid content, or a rejected token.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: an invalid or oversized 2xx answer proves Discord created the message, so createMessage reads it back by its message ID or selects uncertain.", True),
        BranchDefinition(UNCERTAIN, "Discord may have created the message, or accepted it but could not confirm it by read-back, and no further send is allowed; check the channel before sending again.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

ADD_REACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_REACTION_OPERATION_ID),
    (
        BranchDefinition(ADDED, "The message carries the bot's reaction with the emoji.", False),
        BranchDefinition(NOT_FOUND, "Discord knows no such channel, message, or custom emoji.", True),
        BranchDefinition(PROVIDER_REJECTED, "Discord conclusively rejected the reaction, such as a missing Add Reactions permission, a reaction limit, or a rejected token.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
