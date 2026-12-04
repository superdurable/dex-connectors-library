# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Typed Telegram Bot API models generated from the Go connector contract."""

from ._generated.models import AnswerCallbackQueryInput as AnswerCallbackQueryInput
from ._generated.models import AnsweredQuery as AnsweredQuery
from ._generated.models import AnswerInlineQueryInput as AnswerInlineQueryInput
from ._generated.models import Chat as Chat
from ._generated.models import ChatActionResult as ChatActionResult
from ._generated.models import ChatAdministrators as ChatAdministrators
from ._generated.models import ChatMemberSummary as ChatMemberSummary
from ._generated.models import EditMessageTextInput as EditMessageTextInput
from ._generated.models import GetChatInput as GetChatInput
from ._generated.models import GetChatMemberInput as GetChatMemberInput
from ._generated.models import GetFileInput as GetFileInput
from ._generated.models import MediaGroupItem as MediaGroupItem
from ._generated.models import MessageActionResult as MessageActionResult
from ._generated.models import MessageReferenceInput as MessageReferenceInput
from ._generated.models import SendAnimationInput as SendAnimationInput
from ._generated.models import SendAudioInput as SendAudioInput
from ._generated.models import SendChatActionInput as SendChatActionInput
from ._generated.models import SendDocumentInput as SendDocumentInput
from ._generated.models import SendLocationInput as SendLocationInput
from ._generated.models import SendMediaGroupInput as SendMediaGroupInput
from ._generated.models import SendMessageInput as SendMessageInput
from ._generated.models import SendPhotoInput as SendPhotoInput
from ._generated.models import SendStickerInput as SendStickerInput
from ._generated.models import SendVideoInput as SendVideoInput
from ._generated.models import SentMessage as SentMessage
from ._generated.models import SentMessages as SentMessages
from ._generated.models import SetChatDescriptionInput as SetChatDescriptionInput
from ._generated.models import SetChatTitleInput as SetChatTitleInput
from ._generated.models import TelegramFile as TelegramFile

Chat.__doc__ = "Basic non-secret metadata for one accessible Telegram chat."
GetChatInput.__doc__ = "A numeric chat ID or public @username."
SendMessageInput.__doc__ = "One chat destination and plain text message."
SentMessage.__doc__ = "The numeric chat and message IDs with Telegram's Unix creation time."
