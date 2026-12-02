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

CONNECTOR_ID = "telegram"
PROVIDER = "telegram"
EDIT_MESSAGE_TEXT_OPERATION_ID = "editMessageText"
DELETE_MESSAGE_OPERATION_ID = "deleteMessage"
PIN_CHAT_MESSAGE_OPERATION_ID = "pinChatMessage"
UNPIN_CHAT_MESSAGE_OPERATION_ID = "unpinChatMessage"
SEND_CHAT_ACTION_OPERATION_ID = "sendChatAction"
ANSWER_CALLBACK_QUERY_OPERATION_ID = "answerCallbackQuery"
ANSWER_INLINE_QUERY_OPERATION_ID = "answerInlineQuery"
GET_FILE_OPERATION_ID = "getFile"
GET_CHAT_ADMINISTRATORS_OPERATION_ID = "getChatAdministrators"
GET_CHAT_MEMBER_OPERATION_ID = "getChatMember"
LEAVE_CHAT_OPERATION_ID = "leaveChat"
SET_CHAT_DESCRIPTION_OPERATION_ID = "setChatDescription"
SET_CHAT_TITLE_OPERATION_ID = "setChatTitle"
SEND_ANIMATION_OPERATION_ID = "sendAnimation"
SEND_AUDIO_OPERATION_ID = "sendAudio"
SEND_DOCUMENT_OPERATION_ID = "sendDocument"
SEND_PHOTO_OPERATION_ID = "sendPhoto"
SEND_STICKER_OPERATION_ID = "sendSticker"
SEND_VIDEO_OPERATION_ID = "sendVideo"
SEND_LOCATION_OPERATION_ID = "sendLocation"
SEND_MEDIA_GROUP_OPERATION_ID = "sendMediaGroup"
SEND_MESSAGE_OPERATION_ID = "sendMessage"
GET_CHAT_OPERATION_ID = "getChat"
ANSWERED = "answered"
DEFECT = "defect"
DELETED = "deleted"
EDITED = "edited"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LEFT = "left"
NOT_FOUND = "notFound"
PINNED = "pinned"
PROVIDER_REJECTED = "providerRejected"
SENT = "sent"
UNCERTAIN = "uncertain"
UNPINNED = "unpinned"
UPDATED = "updated"

EDIT_MESSAGE_TEXT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, EDIT_MESSAGE_TEXT_OPERATION_ID),
    (
        BranchDefinition(EDITED, "Telegram confirmed the message text.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the edit.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local message ID, chat ID, text, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Telegram confirmed deletion or the message is already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the delete.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat or message ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

PIN_CHAT_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PIN_CHAT_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(PINNED, "Telegram confirmed the message is pinned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the pin.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat or message ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNPIN_CHAT_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNPIN_CHAT_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(UNPINNED, "Telegram confirmed the message is unpinned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the unpin.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat or message ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_CHAT_ACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_CHAT_ACTION_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the transient status.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the action.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat ID, action, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ANSWER_CALLBACK_QUERY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ANSWER_CALLBACK_QUERY_OPERATION_ID),
    (
        BranchDefinition(ANSWERED, "Telegram confirmed the callback answer.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the answer.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local query ID, text, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ANSWER_INLINE_QUERY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ANSWER_INLINE_QUERY_OPERATION_ID),
    (
        BranchDefinition(ANSWERED, "Telegram confirmed the inline answer.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the answer.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local query ID, results JSON, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_FILE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FILE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Telegram returned file metadata.", False),
        BranchDefinition(NOT_FOUND, "Telegram did not recognize the file ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local file ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHAT_ADMINISTRATORS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHAT_ADMINISTRATORS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Telegram returned the administrators.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHAT_MEMBER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHAT_MEMBER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Telegram returned the member.", False),
        BranchDefinition(NOT_FOUND, "Telegram could not find the member.", True),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat or member ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LEAVE_CHAT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, LEAVE_CHAT_OPERATION_ID),
    (
        BranchDefinition(LEFT, "Telegram confirmed the bot left the chat.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the action.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_CHAT_DESCRIPTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_CHAT_DESCRIPTION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Telegram confirmed the description.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the action.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat ID, description, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_CHAT_TITLE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_CHAT_TITLE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Telegram confirmed the title.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the action.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local chat ID, title, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_ANIMATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_ANIMATION_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_AUDIO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_AUDIO_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_PHOTO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_PHOTO_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_STICKER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_STICKER_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_VIDEO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_VIDEO_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_LOCATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_LOCATION_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_MEDIA_GROUP_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_MEDIA_GROUP_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram confirmed the sent message identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The send outcome remained unknown after the cap.", True),
        BranchDefinition(DEFECT, "Input, bot token, or dispatch checkpoint is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Telegram created the message and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Telegram conclusively rejected the send before creating a message.", True),
        BranchDefinition(UNCERTAIN, "Telegram may have created the message, but the send cap was reached or Telegram accepted it without a complete confirmation; check the chat before sending again.", True),
        BranchDefinition(DEFECT, "Local input, bot token, or dispatch fence is invalid before any send.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_CHAT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHAT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Telegram returned the chat metadata.", False),
        BranchDefinition(NOT_FOUND, "Telegram could not find the chat.", True),
        BranchDefinition(PROVIDER_REJECTED, "Telegram rejected the chat lookup or bot credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Telegram returned malformed or oversized chat data.", True),
        BranchDefinition(DEFECT, "Local input or bot token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
