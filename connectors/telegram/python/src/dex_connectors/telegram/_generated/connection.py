# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ANSWER_CALLBACK_QUERY_DEFINITION, ANSWER_INLINE_QUERY_DEFINITION, DELETE_MESSAGE_DEFINITION, EDIT_MESSAGE_TEXT_DEFINITION, GET_CHAT_ADMINISTRATORS_DEFINITION, GET_CHAT_DEFINITION, GET_CHAT_MEMBER_DEFINITION, GET_FILE_DEFINITION, LEAVE_CHAT_DEFINITION, PIN_CHAT_MESSAGE_DEFINITION, SEND_ANIMATION_DEFINITION, SEND_AUDIO_DEFINITION, SEND_CHAT_ACTION_DEFINITION, SEND_DOCUMENT_DEFINITION, SEND_LOCATION_DEFINITION, SEND_MEDIA_GROUP_DEFINITION, SEND_MESSAGE_DEFINITION, SEND_PHOTO_DEFINITION, SEND_STICKER_DEFINITION, SEND_VIDEO_DEFINITION, SET_CHAT_DESCRIPTION_DEFINITION, SET_CHAT_TITLE_DEFINITION, UNPIN_CHAT_MESSAGE_DEFINITION
from ..models import AnswerCallbackQueryInput, AnswerInlineQueryInput, AnsweredQuery, Chat, ChatActionResult, ChatAdministrators, ChatMemberSummary, EditMessageTextInput, GetChatInput, GetChatMemberInput, GetFileInput, MessageActionResult, MessageReferenceInput, SendAnimationInput, SendAudioInput, SendChatActionInput, SendDocumentInput, SendLocationInput, SendMediaGroupInput, SendMessageInput, SendPhotoInput, SendStickerInput, SendVideoInput, SentMessage, SentMessages, SetChatDescriptionInput, SetChatTitleInput, TelegramFile

class Connection:

    __slots__ = ('_edit_message_text', '_delete_message', '_pin_chat_message', '_unpin_chat_message', '_send_chat_action', '_answer_callback_query', '_answer_inline_query', '_get_file', '_get_chat_administrators', '_get_chat_member', '_leave_chat', '_set_chat_description', '_set_chat_title', '_send_animation', '_send_audio', '_send_document', '_send_photo', '_send_sticker', '_send_video', '_send_location', '_send_media_group', '_send_message', '_get_chat', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        edit_message_text: Mutation[EditMessageTextInput, MessageActionResult],
        delete_message: Mutation[MessageReferenceInput, MessageActionResult],
        pin_chat_message: Mutation[MessageReferenceInput, MessageActionResult],
        unpin_chat_message: Mutation[MessageReferenceInput, MessageActionResult],
        send_chat_action: Mutation[SendChatActionInput, ChatActionResult],
        answer_callback_query: Mutation[AnswerCallbackQueryInput, AnsweredQuery],
        answer_inline_query: Mutation[AnswerInlineQueryInput, AnsweredQuery],
        get_file: Query[GetFileInput, TelegramFile],
        get_chat_administrators: Query[GetChatInput, ChatAdministrators],
        get_chat_member: Query[GetChatMemberInput, ChatMemberSummary],
        leave_chat: Mutation[GetChatInput, ChatActionResult],
        set_chat_description: Mutation[SetChatDescriptionInput, ChatActionResult],
        set_chat_title: Mutation[SetChatTitleInput, ChatActionResult],
        send_animation: Mutation[SendAnimationInput, SentMessage],
        send_audio: Mutation[SendAudioInput, SentMessage],
        send_document: Mutation[SendDocumentInput, SentMessage],
        send_photo: Mutation[SendPhotoInput, SentMessage],
        send_sticker: Mutation[SendStickerInput, SentMessage],
        send_video: Mutation[SendVideoInput, SentMessage],
        send_location: Mutation[SendLocationInput, SentMessage],
        send_media_group: Mutation[SendMediaGroupInput, SentMessages],
        send_message: Mutation[SendMessageInput, SentMessage],
        get_chat: Query[GetChatInput, Chat],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or edit_message_text is None or delete_message is None or pin_chat_message is None or unpin_chat_message is None or send_chat_action is None or answer_callback_query is None or answer_inline_query is None or get_file is None or get_chat_administrators is None or get_chat_member is None or leave_chat is None or set_chat_description is None or set_chat_title is None or send_animation is None or send_audio is None or send_document is None or send_photo is None or send_sticker is None or send_video is None or send_location is None or send_media_group is None or send_message is None or get_chat is None:
            raise ValueError("Telegram Bot connection provider and operations are required")
        if edit_message_text.definition().operation != EDIT_MESSAGE_TEXT_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if delete_message.definition().operation != DELETE_MESSAGE_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if pin_chat_message.definition().operation != PIN_CHAT_MESSAGE_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if unpin_chat_message.definition().operation != UNPIN_CHAT_MESSAGE_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_chat_action.definition().operation != SEND_CHAT_ACTION_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if answer_callback_query.definition().operation != ANSWER_CALLBACK_QUERY_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if answer_inline_query.definition().operation != ANSWER_INLINE_QUERY_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if get_file.definition().operation != GET_FILE_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if get_chat_administrators.definition().operation != GET_CHAT_ADMINISTRATORS_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if get_chat_member.definition().operation != GET_CHAT_MEMBER_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if leave_chat.definition().operation != LEAVE_CHAT_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if set_chat_description.definition().operation != SET_CHAT_DESCRIPTION_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if set_chat_title.definition().operation != SET_CHAT_TITLE_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_animation.definition().operation != SEND_ANIMATION_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_audio.definition().operation != SEND_AUDIO_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_document.definition().operation != SEND_DOCUMENT_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_photo.definition().operation != SEND_PHOTO_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_sticker.definition().operation != SEND_STICKER_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_video.definition().operation != SEND_VIDEO_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_location.definition().operation != SEND_LOCATION_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_media_group.definition().operation != SEND_MEDIA_GROUP_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if send_message.definition().operation != SEND_MESSAGE_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        if get_chat.definition().operation != GET_CHAT_DEFINITION.operation:
            raise ValueError("Telegram Bot connection operation identity differs")
        self.reference = reference
        self._edit_message_text = edit_message_text
        self._delete_message = delete_message
        self._pin_chat_message = pin_chat_message
        self._unpin_chat_message = unpin_chat_message
        self._send_chat_action = send_chat_action
        self._answer_callback_query = answer_callback_query
        self._answer_inline_query = answer_inline_query
        self._get_file = get_file
        self._get_chat_administrators = get_chat_administrators
        self._get_chat_member = get_chat_member
        self._leave_chat = leave_chat
        self._set_chat_description = set_chat_description
        self._set_chat_title = set_chat_title
        self._send_animation = send_animation
        self._send_audio = send_audio
        self._send_document = send_document
        self._send_photo = send_photo
        self._send_sticker = send_sticker
        self._send_video = send_video
        self._send_location = send_location
        self._send_media_group = send_media_group
        self._send_message = send_message
        self._get_chat = get_chat
        self._client = client

    def edit_message_text(self) -> Mutation[EditMessageTextInput, MessageActionResult]:
        return self._edit_message_text

    def delete_message(self) -> Mutation[MessageReferenceInput, MessageActionResult]:
        return self._delete_message

    def pin_chat_message(self) -> Mutation[MessageReferenceInput, MessageActionResult]:
        return self._pin_chat_message

    def unpin_chat_message(self) -> Mutation[MessageReferenceInput, MessageActionResult]:
        return self._unpin_chat_message

    def send_chat_action(self) -> Mutation[SendChatActionInput, ChatActionResult]:
        return self._send_chat_action

    def answer_callback_query(self) -> Mutation[AnswerCallbackQueryInput, AnsweredQuery]:
        return self._answer_callback_query

    def answer_inline_query(self) -> Mutation[AnswerInlineQueryInput, AnsweredQuery]:
        return self._answer_inline_query

    def get_file(self) -> Query[GetFileInput, TelegramFile]:
        return self._get_file

    def get_chat_administrators(self) -> Query[GetChatInput, ChatAdministrators]:
        return self._get_chat_administrators

    def get_chat_member(self) -> Query[GetChatMemberInput, ChatMemberSummary]:
        return self._get_chat_member

    def leave_chat(self) -> Mutation[GetChatInput, ChatActionResult]:
        return self._leave_chat

    def set_chat_description(self) -> Mutation[SetChatDescriptionInput, ChatActionResult]:
        return self._set_chat_description

    def set_chat_title(self) -> Mutation[SetChatTitleInput, ChatActionResult]:
        return self._set_chat_title

    def send_animation(self) -> Mutation[SendAnimationInput, SentMessage]:
        return self._send_animation

    def send_audio(self) -> Mutation[SendAudioInput, SentMessage]:
        return self._send_audio

    def send_document(self) -> Mutation[SendDocumentInput, SentMessage]:
        return self._send_document

    def send_photo(self) -> Mutation[SendPhotoInput, SentMessage]:
        return self._send_photo

    def send_sticker(self) -> Mutation[SendStickerInput, SentMessage]:
        return self._send_sticker

    def send_video(self) -> Mutation[SendVideoInput, SentMessage]:
        return self._send_video

    def send_location(self) -> Mutation[SendLocationInput, SentMessage]:
        return self._send_location

    def send_media_group(self) -> Mutation[SendMediaGroupInput, SentMessages]:
        return self._send_media_group

    def send_message(self) -> Mutation[SendMessageInput, SentMessage]:
        return self._send_message

    def get_chat(self) -> Query[GetChatInput, Chat]:
        return self._get_chat

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "telegram.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Telegram Bot connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.telegram.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Telegram Bot client is required")
    return Connection(reference, client.edit_message_text(), client.delete_message(), client.pin_chat_message(), client.unpin_chat_message(), client.send_chat_action(), client.answer_callback_query(), client.answer_inline_query(), client.get_file(), client.get_chat_administrators(), client.get_chat_member(), client.leave_chat(), client.set_chat_description(), client.set_chat_title(), client.send_animation(), client.send_audio(), client.send_document(), client.send_photo(), client.send_sticker(), client.send_video(), client.send_location(), client.send_media_group(), client.send_message(), client.get_chat(), client)

setattr(new_connection, '__module__', 'dex_connectors.telegram.connection')


def new_connection_with_operations(
    edit_message_text: Mutation[EditMessageTextInput, MessageActionResult],
    delete_message: Mutation[MessageReferenceInput, MessageActionResult],
    pin_chat_message: Mutation[MessageReferenceInput, MessageActionResult],
    unpin_chat_message: Mutation[MessageReferenceInput, MessageActionResult],
    send_chat_action: Mutation[SendChatActionInput, ChatActionResult],
    answer_callback_query: Mutation[AnswerCallbackQueryInput, AnsweredQuery],
    answer_inline_query: Mutation[AnswerInlineQueryInput, AnsweredQuery],
    get_file: Query[GetFileInput, TelegramFile],
    get_chat_administrators: Query[GetChatInput, ChatAdministrators],
    get_chat_member: Query[GetChatMemberInput, ChatMemberSummary],
    leave_chat: Mutation[GetChatInput, ChatActionResult],
    set_chat_description: Mutation[SetChatDescriptionInput, ChatActionResult],
    set_chat_title: Mutation[SetChatTitleInput, ChatActionResult],
    send_animation: Mutation[SendAnimationInput, SentMessage],
    send_audio: Mutation[SendAudioInput, SentMessage],
    send_document: Mutation[SendDocumentInput, SentMessage],
    send_photo: Mutation[SendPhotoInput, SentMessage],
    send_sticker: Mutation[SendStickerInput, SentMessage],
    send_video: Mutation[SendVideoInput, SentMessage],
    send_location: Mutation[SendLocationInput, SentMessage],
    send_media_group: Mutation[SendMediaGroupInput, SentMessages],
    send_message: Mutation[SendMessageInput, SentMessage],
    get_chat: Query[GetChatInput, Chat],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, edit_message_text, delete_message, pin_chat_message, unpin_chat_message, send_chat_action, answer_callback_query, answer_inline_query, get_file, get_chat_administrators, get_chat_member, leave_chat, set_chat_description, set_chat_title, send_animation, send_audio, send_document, send_photo, send_sticker, send_video, send_location, send_media_group, send_message, get_chat)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.telegram.connection')


class CredentialMaterialError(ValueError):
    "Stored Telegram Bot credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Telegram Bot stored credential does not match the connector credential fields")
        if set(material) - set(('bot_token',)):
            raise CredentialMaterialError("Telegram Bot stored credential does not match the connector credential fields")
        bot_token = material.get("bot_token")
        if bot_token is not None and not (isinstance(bot_token, str)):
            raise CredentialMaterialError("Telegram Bot credential bot_token has an invalid type")
        if not bot_token:
            raise CredentialMaterialError("Telegram Bot credential bot_token is required")
        return Credentials(SecretString(bot_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Telegram Bot connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Telegram Bot project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Telegram Bot project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.telegram.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Telegram Bot configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Telegram Bot configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Telegram Bot configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Telegram Bot configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
