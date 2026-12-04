# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AnswerCallbackQueryInput, AnswerInlineQueryInput, AnsweredQuery, Chat, ChatActionResult, ChatAdministrators, ChatMemberSummary, EditMessageTextInput, GetChatInput, GetChatMemberInput, GetFileInput, MediaGroupItem, MessageActionResult, MessageReferenceInput, SendAnimationInput, SendAudioInput, SendChatActionInput, SendDocumentInput, SendLocationInput, SendMediaGroupInput, SendMessageInput, SendPhotoInput, SendStickerInput, SendVideoInput, SentMessage, SentMessages, SetChatDescriptionInput, SetChatTitleInput, TelegramFile
from .definitions import CONNECTOR_ID, ANSWERED, ANSWER_CALLBACK_QUERY_DEFINITION, ANSWER_INLINE_QUERY_DEFINITION, DEFECT, DELETED, DELETE_MESSAGE_DEFINITION, EDITED, EDIT_MESSAGE_TEXT_DEFINITION, FOUND, GET_CHAT_ADMINISTRATORS_DEFINITION, GET_CHAT_DEFINITION, GET_CHAT_MEMBER_DEFINITION, GET_FILE_DEFINITION, INVALID_RESPONSE, LEAVE_CHAT_DEFINITION, LEFT, NOT_FOUND, PINNED, PIN_CHAT_MESSAGE_DEFINITION, PROVIDER_REJECTED, SEND_ANIMATION_DEFINITION, SEND_AUDIO_DEFINITION, SEND_CHAT_ACTION_DEFINITION, SEND_DOCUMENT_DEFINITION, SEND_LOCATION_DEFINITION, SEND_MEDIA_GROUP_DEFINITION, SEND_MESSAGE_DEFINITION, SEND_PHOTO_DEFINITION, SEND_STICKER_DEFINITION, SEND_VIDEO_DEFINITION, SENT, SET_CHAT_DESCRIPTION_DEFINITION, SET_CHAT_TITLE_DEFINITION, UNCERTAIN, UNPINNED, UNPIN_CHAT_MESSAGE_DEFINITION, UPDATED

def edit_message_text_edited(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(EDITED, value, failure)

setattr(edit_message_text_edited, '__module__', "dex_connectors.telegram.telegrammock")

def edit_message_text_provider_rejected(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(edit_message_text_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def edit_message_text_invalid_response(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(edit_message_text_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def edit_message_text_defect(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(edit_message_text_defect, '__module__', "dex_connectors.telegram.telegrammock")

def edit_message_text_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageActionResult]:
    return Case.retry(failure, after_seconds)

setattr(edit_message_text_retry, '__module__', "dex_connectors.telegram.telegrammock")

def edit_message_text_edited_default() -> Case[MessageActionResult]:
    return Case.branch_result(EDITED, MessageActionResult(chat_id='-1001234567890', message_id=52))

setattr(edit_message_text_edited_default, '__module__', "dex_connectors.telegram.telegrammock")

def delete_message_deleted(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_message_deleted, '__module__', "dex_connectors.telegram.telegrammock")

def delete_message_provider_rejected(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_message_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def delete_message_invalid_response(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_message_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def delete_message_defect(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_message_defect, '__module__', "dex_connectors.telegram.telegrammock")

def delete_message_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageActionResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_message_retry, '__module__', "dex_connectors.telegram.telegrammock")

def delete_message_deleted_default() -> Case[MessageActionResult]:
    return Case.branch_result(DELETED, MessageActionResult(chat_id='-1001234567890', message_id=52))

setattr(delete_message_deleted_default, '__module__', "dex_connectors.telegram.telegrammock")

def pin_chat_message_pinned(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PINNED, value, failure)

setattr(pin_chat_message_pinned, '__module__', "dex_connectors.telegram.telegrammock")

def pin_chat_message_provider_rejected(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(pin_chat_message_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def pin_chat_message_invalid_response(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(pin_chat_message_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def pin_chat_message_defect(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(pin_chat_message_defect, '__module__', "dex_connectors.telegram.telegrammock")

def pin_chat_message_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageActionResult]:
    return Case.retry(failure, after_seconds)

setattr(pin_chat_message_retry, '__module__', "dex_connectors.telegram.telegrammock")

def pin_chat_message_pinned_default() -> Case[MessageActionResult]:
    return Case.branch_result(PINNED, MessageActionResult(chat_id='-1001234567890', message_id=52))

setattr(pin_chat_message_pinned_default, '__module__', "dex_connectors.telegram.telegrammock")

def unpin_chat_message_unpinned(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(UNPINNED, value, failure)

setattr(unpin_chat_message_unpinned, '__module__', "dex_connectors.telegram.telegrammock")

def unpin_chat_message_provider_rejected(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unpin_chat_message_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def unpin_chat_message_invalid_response(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(unpin_chat_message_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def unpin_chat_message_defect(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unpin_chat_message_defect, '__module__', "dex_connectors.telegram.telegrammock")

def unpin_chat_message_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageActionResult]:
    return Case.retry(failure, after_seconds)

setattr(unpin_chat_message_retry, '__module__', "dex_connectors.telegram.telegrammock")

def unpin_chat_message_unpinned_default() -> Case[MessageActionResult]:
    return Case.branch_result(UNPINNED, MessageActionResult(chat_id='-1001234567890', message_id=52))

setattr(unpin_chat_message_unpinned_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_chat_action_sent(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(SENT, value, failure)

setattr(send_chat_action_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_chat_action_provider_rejected(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_chat_action_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_chat_action_invalid_response(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(send_chat_action_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def send_chat_action_defect(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_chat_action_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_chat_action_retry(failure: Failure, after_seconds: float = 0) -> Case[ChatActionResult]:
    return Case.retry(failure, after_seconds)

setattr(send_chat_action_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_chat_action_sent_default() -> Case[ChatActionResult]:
    return Case.branch_result(SENT, ChatActionResult(chat_id='-1001234567890'))

setattr(send_chat_action_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def answer_callback_query_answered(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(ANSWERED, value, failure)

setattr(answer_callback_query_answered, '__module__', "dex_connectors.telegram.telegrammock")

def answer_callback_query_provider_rejected(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(answer_callback_query_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def answer_callback_query_invalid_response(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(answer_callback_query_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def answer_callback_query_defect(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(DEFECT, value, failure)

setattr(answer_callback_query_defect, '__module__', "dex_connectors.telegram.telegrammock")

def answer_callback_query_retry(failure: Failure, after_seconds: float = 0) -> Case[AnsweredQuery]:
    return Case.retry(failure, after_seconds)

setattr(answer_callback_query_retry, '__module__', "dex_connectors.telegram.telegrammock")

def answer_callback_query_answered_default() -> Case[AnsweredQuery]:
    return Case.branch_result(ANSWERED, AnsweredQuery(answered=True))

setattr(answer_callback_query_answered_default, '__module__', "dex_connectors.telegram.telegrammock")

def answer_inline_query_answered(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(ANSWERED, value, failure)

setattr(answer_inline_query_answered, '__module__', "dex_connectors.telegram.telegrammock")

def answer_inline_query_provider_rejected(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(answer_inline_query_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def answer_inline_query_invalid_response(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(answer_inline_query_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def answer_inline_query_defect(value: AnsweredQuery, failure: Failure | None = None) -> Case[AnsweredQuery]:
    return Case.branch_result(DEFECT, value, failure)

setattr(answer_inline_query_defect, '__module__', "dex_connectors.telegram.telegrammock")

def answer_inline_query_retry(failure: Failure, after_seconds: float = 0) -> Case[AnsweredQuery]:
    return Case.retry(failure, after_seconds)

setattr(answer_inline_query_retry, '__module__', "dex_connectors.telegram.telegrammock")

def answer_inline_query_answered_default() -> Case[AnsweredQuery]:
    return Case.branch_result(ANSWERED, AnsweredQuery(answered=True))

setattr(answer_inline_query_answered_default, '__module__', "dex_connectors.telegram.telegrammock")

def get_file_found(value: TelegramFile, failure: Failure | None = None) -> Case[TelegramFile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_file_found, '__module__', "dex_connectors.telegram.telegrammock")

def get_file_not_found(value: TelegramFile, failure: Failure | None = None) -> Case[TelegramFile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_file_not_found, '__module__', "dex_connectors.telegram.telegrammock")

def get_file_provider_rejected(value: TelegramFile, failure: Failure | None = None) -> Case[TelegramFile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_file_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def get_file_invalid_response(value: TelegramFile, failure: Failure | None = None) -> Case[TelegramFile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_file_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def get_file_defect(value: TelegramFile, failure: Failure | None = None) -> Case[TelegramFile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_file_defect, '__module__', "dex_connectors.telegram.telegrammock")

def get_file_retry(failure: Failure, after_seconds: float = 0) -> Case[TelegramFile]:
    return Case.retry(failure, after_seconds)

setattr(get_file_retry, '__module__', "dex_connectors.telegram.telegrammock")

def get_file_found_default() -> Case[TelegramFile]:
    return Case.branch_result(FOUND, TelegramFile(file_id='ABC123', file_unique_id='UNIQUE123', file_size=1024, file_path='documents/example.pdf'))

setattr(get_file_found_default, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_administrators_found(value: ChatAdministrators, failure: Failure | None = None) -> Case[ChatAdministrators]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_chat_administrators_found, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_administrators_provider_rejected(value: ChatAdministrators, failure: Failure | None = None) -> Case[ChatAdministrators]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_chat_administrators_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_administrators_invalid_response(value: ChatAdministrators, failure: Failure | None = None) -> Case[ChatAdministrators]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_chat_administrators_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_administrators_defect(value: ChatAdministrators, failure: Failure | None = None) -> Case[ChatAdministrators]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_chat_administrators_defect, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_administrators_retry(failure: Failure, after_seconds: float = 0) -> Case[ChatAdministrators]:
    return Case.retry(failure, after_seconds)

setattr(get_chat_administrators_retry, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_administrators_found_default() -> Case[ChatAdministrators]:
    return Case.branch_result(FOUND, ChatAdministrators(administrators=(ChatMemberSummary(user_id=42, status='administrator'),)))

setattr(get_chat_administrators_found_default, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_member_found(value: ChatMemberSummary, failure: Failure | None = None) -> Case[ChatMemberSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_chat_member_found, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_member_not_found(value: ChatMemberSummary, failure: Failure | None = None) -> Case[ChatMemberSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_chat_member_not_found, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_member_provider_rejected(value: ChatMemberSummary, failure: Failure | None = None) -> Case[ChatMemberSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_chat_member_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_member_invalid_response(value: ChatMemberSummary, failure: Failure | None = None) -> Case[ChatMemberSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_chat_member_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_member_defect(value: ChatMemberSummary, failure: Failure | None = None) -> Case[ChatMemberSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_chat_member_defect, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_member_retry(failure: Failure, after_seconds: float = 0) -> Case[ChatMemberSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_chat_member_retry, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_member_found_default() -> Case[ChatMemberSummary]:
    return Case.branch_result(FOUND, ChatMemberSummary(user_id=42, status='member'))

setattr(get_chat_member_found_default, '__module__', "dex_connectors.telegram.telegrammock")

def leave_chat_left(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(LEFT, value, failure)

setattr(leave_chat_left, '__module__', "dex_connectors.telegram.telegrammock")

def leave_chat_provider_rejected(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(leave_chat_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def leave_chat_invalid_response(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(leave_chat_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def leave_chat_defect(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(leave_chat_defect, '__module__', "dex_connectors.telegram.telegrammock")

def leave_chat_retry(failure: Failure, after_seconds: float = 0) -> Case[ChatActionResult]:
    return Case.retry(failure, after_seconds)

setattr(leave_chat_retry, '__module__', "dex_connectors.telegram.telegrammock")

def leave_chat_left_default() -> Case[ChatActionResult]:
    return Case.branch_result(LEFT, ChatActionResult(chat_id='-1001234567890'))

setattr(leave_chat_left_default, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_description_updated(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_chat_description_updated, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_description_provider_rejected(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_chat_description_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_description_invalid_response(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_chat_description_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_description_defect(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_chat_description_defect, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_description_retry(failure: Failure, after_seconds: float = 0) -> Case[ChatActionResult]:
    return Case.retry(failure, after_seconds)

setattr(set_chat_description_retry, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_description_updated_default() -> Case[ChatActionResult]:
    return Case.branch_result(UPDATED, ChatActionResult(chat_id='-1001234567890'))

setattr(set_chat_description_updated_default, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_title_updated(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_chat_title_updated, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_title_provider_rejected(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_chat_title_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_title_invalid_response(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_chat_title_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_title_defect(value: ChatActionResult, failure: Failure | None = None) -> Case[ChatActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_chat_title_defect, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_title_retry(failure: Failure, after_seconds: float = 0) -> Case[ChatActionResult]:
    return Case.retry(failure, after_seconds)

setattr(set_chat_title_retry, '__module__', "dex_connectors.telegram.telegrammock")

def set_chat_title_updated_default() -> Case[ChatActionResult]:
    return Case.branch_result(UPDATED, ChatActionResult(chat_id='-1001234567890'))

setattr(set_chat_title_updated_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_animation_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_animation_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_animation_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_animation_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_animation_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_animation_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_animation_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_animation_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_animation_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_animation_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_animation_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000))

setattr(send_animation_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_audio_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_audio_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_audio_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_audio_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_audio_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_audio_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_audio_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_audio_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_audio_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_audio_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_audio_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000))

setattr(send_audio_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_document_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_document_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_document_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_document_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_document_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_document_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_document_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_document_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_document_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_document_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_document_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000))

setattr(send_document_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_photo_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_photo_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_photo_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_photo_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_photo_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_photo_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_photo_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_photo_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_photo_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_photo_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_photo_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000))

setattr(send_photo_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_sticker_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_sticker_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_sticker_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_sticker_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_sticker_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_sticker_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_sticker_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_sticker_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_sticker_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_sticker_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_sticker_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000))

setattr(send_sticker_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_video_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_video_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_video_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_video_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_video_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_video_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_video_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_video_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_video_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_video_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_video_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000))

setattr(send_video_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_location_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_location_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_location_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_location_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_location_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_location_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_location_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_location_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_location_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_location_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_location_sent_default() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000))

setattr(send_location_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_media_group_sent(value: SentMessages, failure: Failure | None = None) -> Case[SentMessages]:
    return Case.branch_result(SENT, value, failure)

setattr(send_media_group_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_media_group_provider_rejected(value: SentMessages, failure: Failure | None = None) -> Case[SentMessages]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_media_group_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_media_group_uncertain(value: SentMessages, failure: Failure) -> Case[SentMessages]:
    return Case.uncertain(value, failure)

setattr(send_media_group_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_media_group_defect(value: SentMessages, failure: Failure | None = None) -> Case[SentMessages]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_media_group_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_media_group_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessages]:
    return Case.retry(failure, after_seconds)

setattr(send_media_group_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_media_group_sent_default() -> Case[SentMessages]:
    return Case.branch_result(SENT, SentMessages(messages=(SentMessage(chat_id=-1001234567890, message_id=53, date=1794110000), SentMessage(chat_id=-1001234567890, message_id=54, date=1794110000))))

setattr(send_media_group_sent_default, '__module__', "dex_connectors.telegram.telegrammock")

def send_message_sent(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_message_sent, '__module__', "dex_connectors.telegram.telegrammock")

def send_message_provider_rejected(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_message_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def send_message_uncertain(value: SentMessage, failure: Failure) -> Case[SentMessage]:
    return Case.uncertain(value, failure)

setattr(send_message_uncertain, '__module__', "dex_connectors.telegram.telegrammock")

def send_message_defect(value: SentMessage, failure: Failure | None = None) -> Case[SentMessage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_message_defect, '__module__', "dex_connectors.telegram.telegrammock")

def send_message_retry(failure: Failure, after_seconds: float = 0) -> Case[SentMessage]:
    return Case.retry(failure, after_seconds)

setattr(send_message_retry, '__module__', "dex_connectors.telegram.telegrammock")

def send_message_sent_text() -> Case[SentMessage]:
    return Case.branch_result(SENT, SentMessage(chat_id=-1001234567890, message_id=52, date=1794110000))

setattr(send_message_sent_text, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_found(value: Chat, failure: Failure | None = None) -> Case[Chat]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_chat_found, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_not_found(value: Chat, failure: Failure | None = None) -> Case[Chat]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_chat_not_found, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_provider_rejected(value: Chat, failure: Failure | None = None) -> Case[Chat]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_chat_provider_rejected, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_invalid_response(value: Chat, failure: Failure | None = None) -> Case[Chat]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_chat_invalid_response, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_defect(value: Chat, failure: Failure | None = None) -> Case[Chat]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_chat_defect, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_retry(failure: Failure, after_seconds: float = 0) -> Case[Chat]:
    return Case.retry(failure, after_seconds)

setattr(get_chat_retry, '__module__', "dex_connectors.telegram.telegrammock")

def get_chat_accessible_chat() -> Case[Chat]:
    return Case.branch_result(FOUND, Chat(id=-1001234567890, type='supergroup', title='Meridian Team', username='meridian_team'))

setattr(get_chat_accessible_chat, '__module__', "dex_connectors.telegram.telegrammock")


class Mock:

    def __init__(self, connection_name: str = "telegram") -> None:
        self.edit_message_text_script: Mutation[EditMessageTextInput, MessageActionResult] = Mutation(EDIT_MESSAGE_TEXT_DEFINITION)
        self.edit_message_text_script.default(edit_message_text_edited_default())
        self.delete_message_script: Mutation[MessageReferenceInput, MessageActionResult] = Mutation(DELETE_MESSAGE_DEFINITION)
        self.delete_message_script.default(delete_message_deleted_default())
        self.pin_chat_message_script: Mutation[MessageReferenceInput, MessageActionResult] = Mutation(PIN_CHAT_MESSAGE_DEFINITION)
        self.pin_chat_message_script.default(pin_chat_message_pinned_default())
        self.unpin_chat_message_script: Mutation[MessageReferenceInput, MessageActionResult] = Mutation(UNPIN_CHAT_MESSAGE_DEFINITION)
        self.unpin_chat_message_script.default(unpin_chat_message_unpinned_default())
        self.send_chat_action_script: Mutation[SendChatActionInput, ChatActionResult] = Mutation(SEND_CHAT_ACTION_DEFINITION)
        self.send_chat_action_script.default(send_chat_action_sent_default())
        self.answer_callback_query_script: Mutation[AnswerCallbackQueryInput, AnsweredQuery] = Mutation(ANSWER_CALLBACK_QUERY_DEFINITION)
        self.answer_callback_query_script.default(answer_callback_query_answered_default())
        self.answer_inline_query_script: Mutation[AnswerInlineQueryInput, AnsweredQuery] = Mutation(ANSWER_INLINE_QUERY_DEFINITION)
        self.answer_inline_query_script.default(answer_inline_query_answered_default())
        self.get_file_script: Query[GetFileInput, TelegramFile] = Query(GET_FILE_DEFINITION)
        self.get_file_script.default(get_file_found_default())
        self.get_chat_administrators_script: Query[GetChatInput, ChatAdministrators] = Query(GET_CHAT_ADMINISTRATORS_DEFINITION)
        self.get_chat_administrators_script.default(get_chat_administrators_found_default())
        self.get_chat_member_script: Query[GetChatMemberInput, ChatMemberSummary] = Query(GET_CHAT_MEMBER_DEFINITION)
        self.get_chat_member_script.default(get_chat_member_found_default())
        self.leave_chat_script: Mutation[GetChatInput, ChatActionResult] = Mutation(LEAVE_CHAT_DEFINITION)
        self.leave_chat_script.default(leave_chat_left_default())
        self.set_chat_description_script: Mutation[SetChatDescriptionInput, ChatActionResult] = Mutation(SET_CHAT_DESCRIPTION_DEFINITION)
        self.set_chat_description_script.default(set_chat_description_updated_default())
        self.set_chat_title_script: Mutation[SetChatTitleInput, ChatActionResult] = Mutation(SET_CHAT_TITLE_DEFINITION)
        self.set_chat_title_script.default(set_chat_title_updated_default())
        self.send_animation_script: Mutation[SendAnimationInput, SentMessage] = Mutation(SEND_ANIMATION_DEFINITION)
        self.send_animation_script.default(send_animation_sent_default())
        self.send_audio_script: Mutation[SendAudioInput, SentMessage] = Mutation(SEND_AUDIO_DEFINITION)
        self.send_audio_script.default(send_audio_sent_default())
        self.send_document_script: Mutation[SendDocumentInput, SentMessage] = Mutation(SEND_DOCUMENT_DEFINITION)
        self.send_document_script.default(send_document_sent_default())
        self.send_photo_script: Mutation[SendPhotoInput, SentMessage] = Mutation(SEND_PHOTO_DEFINITION)
        self.send_photo_script.default(send_photo_sent_default())
        self.send_sticker_script: Mutation[SendStickerInput, SentMessage] = Mutation(SEND_STICKER_DEFINITION)
        self.send_sticker_script.default(send_sticker_sent_default())
        self.send_video_script: Mutation[SendVideoInput, SentMessage] = Mutation(SEND_VIDEO_DEFINITION)
        self.send_video_script.default(send_video_sent_default())
        self.send_location_script: Mutation[SendLocationInput, SentMessage] = Mutation(SEND_LOCATION_DEFINITION)
        self.send_location_script.default(send_location_sent_default())
        self.send_media_group_script: Mutation[SendMediaGroupInput, SentMessages] = Mutation(SEND_MEDIA_GROUP_DEFINITION)
        self.send_media_group_script.default(send_media_group_sent_default())
        self.send_message_script: Mutation[SendMessageInput, SentMessage] = Mutation(SEND_MESSAGE_DEFINITION)
        self.send_message_script.default(send_message_sent_text())
        self.get_chat_script: Query[GetChatInput, Chat] = Query(GET_CHAT_DEFINITION)
        self.get_chat_script.default(get_chat_accessible_chat())
        self._connection = new_connection_with_operations(
            edit_message_text=self.edit_message_text_script,
            delete_message=self.delete_message_script,
            pin_chat_message=self.pin_chat_message_script,
            unpin_chat_message=self.unpin_chat_message_script,
            send_chat_action=self.send_chat_action_script,
            answer_callback_query=self.answer_callback_query_script,
            answer_inline_query=self.answer_inline_query_script,
            get_file=self.get_file_script,
            get_chat_administrators=self.get_chat_administrators_script,
            get_chat_member=self.get_chat_member_script,
            leave_chat=self.leave_chat_script,
            set_chat_description=self.set_chat_description_script,
            set_chat_title=self.set_chat_title_script,
            send_animation=self.send_animation_script,
            send_audio=self.send_audio_script,
            send_document=self.send_document_script,
            send_photo=self.send_photo_script,
            send_sticker=self.send_sticker_script,
            send_video=self.send_video_script,
            send_location=self.send_location_script,
            send_media_group=self.send_media_group_script,
            send_message=self.send_message_script,
            get_chat=self.get_chat_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.telegram.telegrammock")

__all__ = [
    "Mock",
    "edit_message_text_edited",
    "edit_message_text_provider_rejected",
    "edit_message_text_invalid_response",
    "edit_message_text_defect",
    "edit_message_text_retry",
    "edit_message_text_edited_default",
    "delete_message_deleted",
    "delete_message_provider_rejected",
    "delete_message_invalid_response",
    "delete_message_defect",
    "delete_message_retry",
    "delete_message_deleted_default",
    "pin_chat_message_pinned",
    "pin_chat_message_provider_rejected",
    "pin_chat_message_invalid_response",
    "pin_chat_message_defect",
    "pin_chat_message_retry",
    "pin_chat_message_pinned_default",
    "unpin_chat_message_unpinned",
    "unpin_chat_message_provider_rejected",
    "unpin_chat_message_invalid_response",
    "unpin_chat_message_defect",
    "unpin_chat_message_retry",
    "unpin_chat_message_unpinned_default",
    "send_chat_action_sent",
    "send_chat_action_provider_rejected",
    "send_chat_action_invalid_response",
    "send_chat_action_defect",
    "send_chat_action_retry",
    "send_chat_action_sent_default",
    "answer_callback_query_answered",
    "answer_callback_query_provider_rejected",
    "answer_callback_query_invalid_response",
    "answer_callback_query_defect",
    "answer_callback_query_retry",
    "answer_callback_query_answered_default",
    "answer_inline_query_answered",
    "answer_inline_query_provider_rejected",
    "answer_inline_query_invalid_response",
    "answer_inline_query_defect",
    "answer_inline_query_retry",
    "answer_inline_query_answered_default",
    "get_file_found",
    "get_file_not_found",
    "get_file_provider_rejected",
    "get_file_invalid_response",
    "get_file_defect",
    "get_file_retry",
    "get_file_found_default",
    "get_chat_administrators_found",
    "get_chat_administrators_provider_rejected",
    "get_chat_administrators_invalid_response",
    "get_chat_administrators_defect",
    "get_chat_administrators_retry",
    "get_chat_administrators_found_default",
    "get_chat_member_found",
    "get_chat_member_not_found",
    "get_chat_member_provider_rejected",
    "get_chat_member_invalid_response",
    "get_chat_member_defect",
    "get_chat_member_retry",
    "get_chat_member_found_default",
    "leave_chat_left",
    "leave_chat_provider_rejected",
    "leave_chat_invalid_response",
    "leave_chat_defect",
    "leave_chat_retry",
    "leave_chat_left_default",
    "set_chat_description_updated",
    "set_chat_description_provider_rejected",
    "set_chat_description_invalid_response",
    "set_chat_description_defect",
    "set_chat_description_retry",
    "set_chat_description_updated_default",
    "set_chat_title_updated",
    "set_chat_title_provider_rejected",
    "set_chat_title_invalid_response",
    "set_chat_title_defect",
    "set_chat_title_retry",
    "set_chat_title_updated_default",
    "send_animation_sent",
    "send_animation_provider_rejected",
    "send_animation_uncertain",
    "send_animation_defect",
    "send_animation_retry",
    "send_animation_sent_default",
    "send_audio_sent",
    "send_audio_provider_rejected",
    "send_audio_uncertain",
    "send_audio_defect",
    "send_audio_retry",
    "send_audio_sent_default",
    "send_document_sent",
    "send_document_provider_rejected",
    "send_document_uncertain",
    "send_document_defect",
    "send_document_retry",
    "send_document_sent_default",
    "send_photo_sent",
    "send_photo_provider_rejected",
    "send_photo_uncertain",
    "send_photo_defect",
    "send_photo_retry",
    "send_photo_sent_default",
    "send_sticker_sent",
    "send_sticker_provider_rejected",
    "send_sticker_uncertain",
    "send_sticker_defect",
    "send_sticker_retry",
    "send_sticker_sent_default",
    "send_video_sent",
    "send_video_provider_rejected",
    "send_video_uncertain",
    "send_video_defect",
    "send_video_retry",
    "send_video_sent_default",
    "send_location_sent",
    "send_location_provider_rejected",
    "send_location_uncertain",
    "send_location_defect",
    "send_location_retry",
    "send_location_sent_default",
    "send_media_group_sent",
    "send_media_group_provider_rejected",
    "send_media_group_uncertain",
    "send_media_group_defect",
    "send_media_group_retry",
    "send_media_group_sent_default",
    "send_message_sent",
    "send_message_provider_rejected",
    "send_message_uncertain",
    "send_message_defect",
    "send_message_retry",
    "send_message_sent_text",
    "get_chat_found",
    "get_chat_not_found",
    "get_chat_provider_rejected",
    "get_chat_invalid_response",
    "get_chat_defect",
    "get_chat_retry",
    "get_chat_accessible_chat",
]
