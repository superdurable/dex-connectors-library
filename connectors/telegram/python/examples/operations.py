# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Telegram management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.telegram import (
    AnswerCallbackQueryInput,
    AnsweredQuery,
    AnswerInlineQueryInput,
    ChatActionResult,
    ChatAdministrators,
    ChatMemberSummary,
    Connection,
    EditMessageTextInput,
    GetChatInput,
    GetChatMemberInput,
    GetFileInput,
    MessageActionResult,
    MessageReferenceInput,
    SendAnimationInput,
    SendAudioInput,
    SendChatActionInput,
    SendDocumentInput,
    SendLocationInput,
    SendMediaGroupInput,
    SendPhotoInput,
    SendStickerInput,
    SendVideoInput,
    SentMessage,
    SentMessages,
    SetChatDescriptionInput,
    SetChatTitleInput,
    TelegramFile,
    new_answer_callback_query_step,
    new_answer_inline_query_step,
    new_delete_message_step,
    new_edit_message_text_step,
    new_get_chat_administrators_step,
    new_get_chat_member_step,
    new_get_file_step,
    new_leave_chat_step,
    new_pin_chat_message_step,
    new_send_animation_step,
    new_send_audio_step,
    new_send_chat_action_step,
    new_send_document_step,
    new_send_location_step,
    new_send_media_group_step,
    new_send_photo_step,
    new_send_sticker_step,
    new_send_video_step,
    new_set_chat_description_step,
    new_set_chat_title_step,
    new_unpin_chat_message_step,
)

CONNECTION_NAME = "telegram"


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _EditMessageTextCompleted(dex.Step[MutationResult[MessageActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramEditMessageTextCompleted"

    def execute(self, context: dex.Context, input: MutationResult[MessageActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class EditMessageTextFlow(dex.Flow[EditMessageTextInput]):
    """Replace the plain text of a bot-editable chat message."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _EditMessageTextCompleted()
        self._operation = new_edit_message_text_step(
            step_type="TelegramEditMessageText",
            step_input_type=EditMessageTextInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Replace the plain text of a bot-editable chat message.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            edited=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramEditMessageTextPython"

    def get_steps(self) -> dex.StepList[EditMessageTextInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _DeleteMessageCompleted(dex.Step[MutationResult[MessageActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramDeleteMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[MessageActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteMessageFlow(dex.Flow[MessageReferenceInput]):
    """Delete a chat message within Telegram's deletion limits."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteMessageCompleted()
        self._operation = new_delete_message_step(
            step_type="TelegramDeleteMessage",
            step_input_type=MessageReferenceInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Delete a chat message within Telegram's deletion limits.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramDeleteMessagePython"

    def get_steps(self) -> dex.StepList[MessageReferenceInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _PinChatMessageCompleted(dex.Step[MutationResult[MessageActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramPinChatMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[MessageActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PinChatMessageFlow(dex.Flow[MessageReferenceInput]):
    """Add a message to the chat's pinned messages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PinChatMessageCompleted()
        self._operation = new_pin_chat_message_step(
            step_type="TelegramPinChatMessage",
            step_input_type=MessageReferenceInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Add a message to the chat's pinned messages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            pinned=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramPinChatMessagePython"

    def get_steps(self) -> dex.StepList[MessageReferenceInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _UnpinChatMessageCompleted(dex.Step[MutationResult[MessageActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramUnpinChatMessageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[MessageActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UnpinChatMessageFlow(dex.Flow[MessageReferenceInput]):
    """Remove one selected message from the chat's pinned messages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UnpinChatMessageCompleted()
        self._operation = new_unpin_chat_message_step(
            step_type="TelegramUnpinChatMessage",
            step_input_type=MessageReferenceInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Remove one selected message from the chat's pinned messages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            unpinned=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramUnpinChatMessagePython"

    def get_steps(self) -> dex.StepList[MessageReferenceInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendChatActionCompleted(dex.Step[MutationResult[ChatActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramSendChatActionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChatActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendChatActionFlow(dex.Flow[SendChatActionInput]):
    """Show a transient typing or upload status in a chat."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendChatActionCompleted()
        self._operation = new_send_chat_action_step(
            step_type="TelegramSendChatAction",
            step_input_type=SendChatActionInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Show a transient typing or upload status in a chat.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendChatActionPython"

    def get_steps(self) -> dex.StepList[SendChatActionInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _AnswerCallbackQueryCompleted(dex.Step[MutationResult[AnsweredQuery]]):
    def get_step_type(self) -> str:
        return "TelegramAnswerCallbackQueryCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AnsweredQuery]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AnswerCallbackQueryFlow(dex.Flow[AnswerCallbackQueryInput]):
    """Acknowledge a callback query and optionally show a notification."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AnswerCallbackQueryCompleted()
        self._operation = new_answer_callback_query_step(
            step_type="TelegramAnswerCallbackQuery",
            step_input_type=AnswerCallbackQueryInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Acknowledge a callback query and optionally show a notification.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            answered=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramAnswerCallbackQueryPython"

    def get_steps(self) -> dex.StepList[AnswerCallbackQueryInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _AnswerInlineQueryCompleted(dex.Step[MutationResult[AnsweredQuery]]):
    def get_step_type(self) -> str:
        return "TelegramAnswerInlineQueryCompleted"

    def execute(self, context: dex.Context, input: MutationResult[AnsweredQuery]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AnswerInlineQueryFlow(dex.Flow[AnswerInlineQueryInput]):
    """Send up to 50 JSON inline results for an inline query."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AnswerInlineQueryCompleted()
        self._operation = new_answer_inline_query_step(
            step_type="TelegramAnswerInlineQuery",
            step_input_type=AnswerInlineQueryInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send up to 50 JSON inline results for an inline query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            answered=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramAnswerInlineQueryPython"

    def get_steps(self) -> dex.StepList[AnswerInlineQueryInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _GetFileCompleted(dex.Step[QueryResult[TelegramFile]]):
    def get_step_type(self) -> str:
        return "TelegramGetFileCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TelegramFile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetFileFlow(dex.Flow[GetFileInput]):
    """Read Telegram file metadata without exposing the bot token."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetFileCompleted()
        self._operation = new_get_file_step(
            step_type="TelegramGetFile",
            step_input_type=GetFileInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Read Telegram file metadata without exposing the bot token.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramGetFilePython"

    def get_steps(self) -> dex.StepList[GetFileInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _GetChatAdministratorsCompleted(dex.Step[QueryResult[ChatAdministrators]]):
    def get_step_type(self) -> str:
        return "TelegramGetChatAdministratorsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChatAdministrators]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetChatAdministratorsFlow(dex.Flow[GetChatInput]):
    """Read administrator user IDs and statuses without profile details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetChatAdministratorsCompleted()
        self._operation = new_get_chat_administrators_step(
            step_type="TelegramGetChatAdministrators",
            step_input_type=GetChatInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Read administrator user IDs and statuses without profile details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramGetChatAdministratorsPython"

    def get_steps(self) -> dex.StepList[GetChatInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _GetChatMemberCompleted(dex.Step[QueryResult[ChatMemberSummary]]):
    def get_step_type(self) -> str:
        return "TelegramGetChatMemberCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ChatMemberSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetChatMemberFlow(dex.Flow[GetChatMemberInput]):
    """Read a member's numeric user ID and status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetChatMemberCompleted()
        self._operation = new_get_chat_member_step(
            step_type="TelegramGetChatMember",
            step_input_type=GetChatMemberInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Read a member's numeric user ID and status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramGetChatMemberPython"

    def get_steps(self) -> dex.StepList[GetChatMemberInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _LeaveChatCompleted(dex.Step[MutationResult[ChatActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramLeaveChatCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChatActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class LeaveChatFlow(dex.Flow[GetChatInput]):
    """Leave a group, supergroup, or channel accessible to the bot."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _LeaveChatCompleted()
        self._operation = new_leave_chat_step(
            step_type="TelegramLeaveChat",
            step_input_type=GetChatInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Leave a group, supergroup, or channel accessible to the bot.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            left=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramLeaveChatPython"

    def get_steps(self) -> dex.StepList[GetChatInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SetChatDescriptionCompleted(dex.Step[MutationResult[ChatActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramSetChatDescriptionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChatActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetChatDescriptionFlow(dex.Flow[SetChatDescriptionInput]):
    """Replace a chat's description."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetChatDescriptionCompleted()
        self._operation = new_set_chat_description_step(
            step_type="TelegramSetChatDescription",
            step_input_type=SetChatDescriptionInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Replace a chat's description.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSetChatDescriptionPython"

    def get_steps(self) -> dex.StepList[SetChatDescriptionInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SetChatTitleCompleted(dex.Step[MutationResult[ChatActionResult]]):
    def get_step_type(self) -> str:
        return "TelegramSetChatTitleCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ChatActionResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetChatTitleFlow(dex.Flow[SetChatTitleInput]):
    """Replace a chat's title."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetChatTitleCompleted()
        self._operation = new_set_chat_title_step(
            step_type="TelegramSetChatTitle",
            step_input_type=SetChatTitleInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Replace a chat's title.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSetChatTitlePython"

    def get_steps(self) -> dex.StepList[SetChatTitleInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendAnimationCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "TelegramSendAnimationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendAnimationFlow(dex.Flow[SendAnimationInput]):
    """Send animation to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendAnimationCompleted()
        self._operation = new_send_animation_step(
            step_type="TelegramSendAnimation",
            step_input_type=SendAnimationInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send animation to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendAnimationPython"

    def get_steps(self) -> dex.StepList[SendAnimationInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendAudioCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "TelegramSendAudioCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendAudioFlow(dex.Flow[SendAudioInput]):
    """Send audio to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendAudioCompleted()
        self._operation = new_send_audio_step(
            step_type="TelegramSendAudio",
            step_input_type=SendAudioInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send audio to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendAudioPython"

    def get_steps(self) -> dex.StepList[SendAudioInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendDocumentCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "TelegramSendDocumentCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendDocumentFlow(dex.Flow[SendDocumentInput]):
    """Send document to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendDocumentCompleted()
        self._operation = new_send_document_step(
            step_type="TelegramSendDocument",
            step_input_type=SendDocumentInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send document to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendDocumentPython"

    def get_steps(self) -> dex.StepList[SendDocumentInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendPhotoCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "TelegramSendPhotoCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendPhotoFlow(dex.Flow[SendPhotoInput]):
    """Send photo to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendPhotoCompleted()
        self._operation = new_send_photo_step(
            step_type="TelegramSendPhoto",
            step_input_type=SendPhotoInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send photo to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendPhotoPython"

    def get_steps(self) -> dex.StepList[SendPhotoInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendStickerCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "TelegramSendStickerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendStickerFlow(dex.Flow[SendStickerInput]):
    """Send sticker to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendStickerCompleted()
        self._operation = new_send_sticker_step(
            step_type="TelegramSendSticker",
            step_input_type=SendStickerInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send sticker to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendStickerPython"

    def get_steps(self) -> dex.StepList[SendStickerInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendVideoCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "TelegramSendVideoCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendVideoFlow(dex.Flow[SendVideoInput]):
    """Send video to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendVideoCompleted()
        self._operation = new_send_video_step(
            step_type="TelegramSendVideo",
            step_input_type=SendVideoInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send video to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendVideoPython"

    def get_steps(self) -> dex.StepList[SendVideoInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendLocationCompleted(dex.Step[MutationResult[SentMessage]]):
    def get_step_type(self) -> str:
        return "TelegramSendLocationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendLocationFlow(dex.Flow[SendLocationInput]):
    """Send location to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendLocationCompleted()
        self._operation = new_send_location_step(
            step_type="TelegramSendLocation",
            step_input_type=SendLocationInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send location to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendLocationPython"

    def get_steps(self) -> dex.StepList[SendLocationInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:telegram group-label:"Telegram"
# dex:explanation text:"Return the successful result."
class _SendMediaGroupCompleted(dex.Step[MutationResult[SentMessages]]):
    def get_step_type(self) -> str:
        return "TelegramSendMediaGroupCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentMessages]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendMediaGroupFlow(dex.Flow[SendMediaGroupInput]):
    """Send media group to one bot-accessible chat with a bounded resend cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendMediaGroupCompleted()
        self._operation = new_send_media_group_step(
            step_type="TelegramSendMediaGroup",
            step_input_type=SendMediaGroupInput,
            annotations={
                "groupId": "telegram",
                "groupLabel": "Telegram",
                "explanation": "Send media group to one bot-accessible chat with a bounded resend cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "TelegramSendMediaGroupPython"

    def get_steps(self) -> dex.StepList[SendMediaGroupInput]:
        """Register the Telegram operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
