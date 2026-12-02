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

CONNECTOR_ID = "microsoft-teams"
PROVIDER = "microsoft"
LIST_THREAD_REPLIES_OPERATION_ID = "listThreadReplies"
POST_CHANNEL_MESSAGE_OPERATION_ID = "postChannelMessage"
POST_THREAD_REPLY_OPERATION_ID = "postThreadReply"
POST_CHAT_MESSAGE_OPERATION_ID = "postChatMessage"
LIST_CHANNELS_OPERATION_ID = "listChannels"
GET_CHANNEL_OPERATION_ID = "getChannel"
LIST_CHANNEL_MESSAGES_OPERATION_ID = "listChannelMessages"
GET_CHANNEL_MESSAGE_OPERATION_ID = "getChannelMessage"
LIST_CHATS_OPERATION_ID = "listChats"
GET_CHAT_OPERATION_ID = "getChat"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
READ = "read"
SENT = "sent"
UNCERTAIN = "uncertain"

LIST_THREAD_REPLIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_THREAD_REPLIES_OPERATION_ID),
    (
        BranchDefinition(READ, "One page of replies was read; it may be empty.", False),
        BranchDefinition(NOT_FOUND, "The team, channel, or message does not exist or the connected account cannot see it.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Graph conclusively rejected the read, such as a missing ChannelMessage.Read.All administrator consent or an expired authorization.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft Graph returned an invalid or oversized reply page, or a next-page link to another host.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

POST_CHANNEL_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, POST_CHANNEL_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Teams stored the message, including one an earlier attempt of this Step execution sent and the read-back found.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Graph conclusively rejected the message, such as an unknown or archived channel, a non-member account, or invalid HTML; nothing was posted.", True),
        BranchDefinition(UNCERTAIN, "The message may have been sent, and neither a response nor a read-back confirmed it before the send cap was reached or several matching messages were found; a 2xx whose unusable response gave no savable message ID also selects it.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

POST_THREAD_REPLY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, POST_THREAD_REPLY_OPERATION_ID),
    (
        BranchDefinition(SENT, "Teams stored the message, including one an earlier attempt of this Step execution sent and the read-back found.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Graph conclusively rejected the message, such as an unknown or archived channel, a non-member account, or invalid HTML; nothing was posted.", True),
        BranchDefinition(UNCERTAIN, "The message may have been sent, and neither a response nor a read-back confirmed it before the send cap was reached or several matching messages were found; a 2xx whose unusable response gave no savable message ID also selects it.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

POST_CHAT_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, POST_CHAT_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Teams stored the message in the chat.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Graph conclusively rejected the message, such as an unknown chat, an account that left it, or invalid HTML; nothing was sent.", True),
        BranchDefinition(UNCERTAIN, "The message may have been sent, and no response confirmed it before the send cap was reached, or Graph accepted it with an unusable response; the connection cannot read chats to check.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_CHANNELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CHANNELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "A page of channels was listed.", False),
        BranchDefinition(NOT_FOUND, "The team is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the channel list.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned invalid channel metadata.", True),
        BranchDefinition(DEFECT, "Local input or configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHANNEL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The channel was found.", False),
        BranchDefinition(NOT_FOUND, "The team or channel is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the channel read.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned invalid channel metadata.", True),
        BranchDefinition(DEFECT, "Local input or configuration is invalid.", True),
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
        BranchDefinition(LISTED, "A page of messages was listed.", False),
        BranchDefinition(NOT_FOUND, "The team or channel is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the message list.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned invalid messages.", True),
        BranchDefinition(DEFECT, "Local input or configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHANNEL_MESSAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHANNEL_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The message was found.", False),
        BranchDefinition(NOT_FOUND, "The message is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the message read.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned an invalid message.", True),
        BranchDefinition(DEFECT, "Local input or configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CHATS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CHATS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "A page of chats was listed.", False),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the chat list.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned invalid chat metadata.", True),
        BranchDefinition(DEFECT, "Local input or configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHAT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHAT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The chat was found.", False),
        BranchDefinition(NOT_FOUND, "The chat is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the chat read.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned invalid chat metadata.", True),
        BranchDefinition(DEFECT, "Local input or configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
