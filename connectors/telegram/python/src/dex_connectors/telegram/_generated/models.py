# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# EditMessageTextInput replaces plain text on one bot-editable chat message.
@dataclass(frozen=True, slots=True)
class EditMessageTextInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # MessageID is the positive Telegram message ID within the chat.
    message_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'messageId'})
    # Text is 1 through 4096 UTF-8 characters.
    text: str = ''


setattr(EditMessageTextInput, '__module__', 'dex_connectors.telegram.models')


# MessageActionResult identifies a confirmed message action without message content.
@dataclass(frozen=True, slots=True)
class MessageActionResult:
    # ChatID is the requested chat ID or @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # MessageID is the selected message ID.
    message_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'messageId'})


setattr(MessageActionResult, '__module__', 'dex_connectors.telegram.models')


# MessageReferenceInput identifies one message in one chat.
@dataclass(frozen=True, slots=True)
class MessageReferenceInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # MessageID is the positive Telegram message ID within the chat.
    message_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'messageId'})


setattr(MessageReferenceInput, '__module__', 'dex_connectors.telegram.models')


# SendChatActionInput broadcasts a transient bot activity.
@dataclass(frozen=True, slots=True)
class SendChatActionInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Action is a documented Telegram activity such as typing.
    action: str = ''


setattr(SendChatActionInput, '__module__', 'dex_connectors.telegram.models')


# ChatActionResult identifies the chat whose action Telegram confirmed.
@dataclass(frozen=True, slots=True)
class ChatActionResult:
    # ChatID is the requested chat ID or @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})


setattr(ChatActionResult, '__module__', 'dex_connectors.telegram.models')


# AnswerCallbackQueryInput acknowledges one Telegram callback.
@dataclass(frozen=True, slots=True)
class AnswerCallbackQueryInput:
    # QueryID is the opaque callback query ID from a Telegram update.
    query_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'queryId'})
    # Text is an optional notification of at most 200 UTF-8 characters.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(AnswerCallbackQueryInput, '__module__', 'dex_connectors.telegram.models')


# AnsweredQuery confirms a callback or inline query response without echoing its content.
@dataclass(frozen=True, slots=True)
class AnsweredQuery:
    # Answered is true when Telegram confirmed the answer.
    answered: bool = False


setattr(AnsweredQuery, '__module__', 'dex_connectors.telegram.models')


# AnswerInlineQueryInput supplies JSON results for one inline query.
@dataclass(frozen=True, slots=True)
class AnswerInlineQueryInput:
    # QueryID is the opaque inline query ID from a Telegram update.
    query_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'queryId'})
    # ResultsJSON is a JSON array of at most 50 Bot API InlineQueryResult objects.
    results_json: str = _dataclass_field(default='', metadata={'dex_json_name': 'resultsJson'})


setattr(AnswerInlineQueryInput, '__module__', 'dex_connectors.telegram.models')


# GetFileInput identifies a Telegram file.
@dataclass(frozen=True, slots=True)
class GetFileInput:
    # FileID is the opaque file ID returned by Telegram.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})


setattr(GetFileInput, '__module__', 'dex_connectors.telegram.models')


# TelegramFile contains metadata needed to locate a Telegram file.
@dataclass(frozen=True, slots=True)
class TelegramFile:
    # FileID is reusable for Bot API calls.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # FileUniqueID is stable across bots but cannot be used to download the file.
    file_unique_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileUniqueId'})
    # FileSize is the optional size in bytes.
    file_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'fileSize'})
    # FilePath is the provider path, without the bot token or download URL.
    file_path: str = _dataclass_field(default='', metadata={'dex_json_name': 'filePath'})


setattr(TelegramFile, '__module__', 'dex_connectors.telegram.models')


# GetChatInput selects a numeric chat ID or public @username.
@dataclass(frozen=True, slots=True)
class GetChatInput:
    # ChatID is a decimal chat ID or an @username visible to the bot.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})


setattr(GetChatInput, '__module__', 'dex_connectors.telegram.models')


# ChatMemberSummary excludes a member's name, username, and profile data.
@dataclass(frozen=True, slots=True)
class ChatMemberSummary:
    # UserID is the Telegram user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})
    # Status is creator, administrator, member, restricted, left, or kicked.
    status: str = ''


setattr(ChatMemberSummary, '__module__', 'dex_connectors.telegram.models')


# ChatAdministrators contains only administrator IDs and statuses.
@dataclass(frozen=True, slots=True)
class ChatAdministrators:
    # Administrators are the chat's administrators.
    administrators: tuple[ChatMemberSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'administrators', _replace_nil_slices(self.administrators, 1))


ChatAdministrators.__annotations__['administrators'] = tuple[ChatMemberSummary, ...] | None
ChatAdministrators.__dataclass_fields__['administrators'].type = tuple[ChatMemberSummary, ...] | None
setattr(ChatAdministrators, '__module__', 'dex_connectors.telegram.models')


# GetChatMemberInput identifies a bot-visible chat member.
@dataclass(frozen=True, slots=True)
class GetChatMemberInput:
    # ChatID is the numeric chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # UserID is the positive numeric Telegram user ID.
    user_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'userId'})


setattr(GetChatMemberInput, '__module__', 'dex_connectors.telegram.models')


# SetChatDescriptionInput replaces a chat description.
@dataclass(frozen=True, slots=True)
class SetChatDescriptionInput:
    # ChatID is the numeric chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Description is a Telegram description of at most 255 UTF-8 characters; blank clears it.
    description: str = ''


setattr(SetChatDescriptionInput, '__module__', 'dex_connectors.telegram.models')


# SetChatTitleInput replaces a chat title.
@dataclass(frozen=True, slots=True)
class SetChatTitleInput:
    # ChatID is the numeric chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Title is 1 through 128 UTF-8 characters.
    title: str = ''


setattr(SetChatTitleInput, '__module__', 'dex_connectors.telegram.models')


# SendAnimationInput sends one animation.
@dataclass(frozen=True, slots=True)
class SendAnimationInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Media is a Telegram file ID or public HTTPS URL without credentials.
    media: str = ''
    # Caption is optional UTF-8 text up to 1024 characters.
    caption: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SendAnimationInput, '__module__', 'dex_connectors.telegram.models')


# SentMessage identifies a Telegram message created by sendMessage.
@dataclass(frozen=True, slots=True)
class SentMessage:
    # ChatID is the numeric destination chat ID returned by Telegram.
    chat_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'chatId'})
    # MessageID identifies the message within its chat.
    message_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'messageId'})
    # Date is the provider's Unix creation time in seconds.
    date: int = 0


setattr(SentMessage, '__module__', 'dex_connectors.telegram.models')


# SendAudioInput sends one audio file.
@dataclass(frozen=True, slots=True)
class SendAudioInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Media is a Telegram file ID or public HTTPS URL without credentials.
    media: str = ''
    # Caption is optional UTF-8 text up to 1024 characters.
    caption: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SendAudioInput, '__module__', 'dex_connectors.telegram.models')


# SendDocumentInput sends one document.
@dataclass(frozen=True, slots=True)
class SendDocumentInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Media is a Telegram file ID or public HTTPS URL without credentials.
    media: str = ''
    # Caption is optional UTF-8 text up to 1024 characters.
    caption: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SendDocumentInput, '__module__', 'dex_connectors.telegram.models')


# SendPhotoInput sends one photo.
@dataclass(frozen=True, slots=True)
class SendPhotoInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Media is a Telegram file ID or public HTTPS URL without credentials.
    media: str = ''
    # Caption is optional UTF-8 text up to 1024 characters.
    caption: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SendPhotoInput, '__module__', 'dex_connectors.telegram.models')


# SendStickerInput sends one sticker without a caption.
@dataclass(frozen=True, slots=True)
class SendStickerInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Media is a sticker file ID or public HTTPS URL.
    media: str = ''


setattr(SendStickerInput, '__module__', 'dex_connectors.telegram.models')


# SendVideoInput sends one video.
@dataclass(frozen=True, slots=True)
class SendVideoInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Media is a Telegram file ID or public HTTPS URL without credentials.
    media: str = ''
    # Caption is optional UTF-8 text up to 1024 characters.
    caption: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SendVideoInput, '__module__', 'dex_connectors.telegram.models')


# SendLocationInput sends one geographic point.
@dataclass(frozen=True, slots=True)
class SendLocationInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Latitude is degrees from -90 through 90.
    latitude: float = 0.0
    # Longitude is degrees from -180 through 180.
    longitude: float = 0.0


setattr(SendLocationInput, '__module__', 'dex_connectors.telegram.models')


# MediaGroupItem names one photo or video in a Telegram album.
@dataclass(frozen=True, slots=True)
class MediaGroupItem:
    # Type is photo or video.
    type: str = ''
    # Media is a Telegram file ID or public HTTPS URL.
    media: str = ''
    # Caption is optional UTF-8 text up to 1024 characters.
    caption: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(MediaGroupItem, '__module__', 'dex_connectors.telegram.models')


# SendMediaGroupInput sends an album of two through ten photos or videos.
@dataclass(frozen=True, slots=True)
class SendMediaGroupInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Media is the ordered album content.
    media: tuple[MediaGroupItem, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'media', _replace_nil_slices(self.media, 1))


SendMediaGroupInput.__annotations__['media'] = tuple[MediaGroupItem, ...] | None
SendMediaGroupInput.__dataclass_fields__['media'].type = tuple[MediaGroupItem, ...] | None
setattr(SendMediaGroupInput, '__module__', 'dex_connectors.telegram.models')


# SentMessages contains confirmed Telegram messages from one album send.
@dataclass(frozen=True, slots=True)
class SentMessages:
    # Messages are the provider-confirmed message identities in album order.
    messages: tuple[SentMessage, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'messages', _replace_nil_slices(self.messages, 1))


SentMessages.__annotations__['messages'] = tuple[SentMessage, ...] | None
SentMessages.__dataclass_fields__['messages'].type = tuple[SentMessage, ...] | None
setattr(SentMessages, '__module__', 'dex_connectors.telegram.models')


# SendMessageInput sends plain text to one bot-accessible chat.
@dataclass(frozen=True, slots=True)
class SendMessageInput:
    # ChatID is a decimal chat ID or public @username.
    chat_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'chatId'})
    # Text is 1 through 4096 UTF-8 characters; Telegram may further reject invalid entities.
    text: str = ''


setattr(SendMessageInput, '__module__', 'dex_connectors.telegram.models')


# Chat contains basic non-secret metadata returned by Telegram getChat.
@dataclass(frozen=True, slots=True)
class Chat:
    # ID is Telegram's stable numeric chat identifier.
    id: int = 0
    # Type is private, group, supergroup, or channel.
    type: str = ''
    # Title is the current display title for a group or channel.
    title: str = ''
    # Username is the optional public @username without its prefix.
    username: str = ''


setattr(Chat, '__module__', 'dex_connectors.telegram.models')
