# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public operation-specific Telegram Step factories."""

from collections.abc import Callable as Callable
from collections.abc import Mapping as Mapping
from typing import TypeVar as TypeVar

import dex as dex
from dex_connectors.sdk import MutationResult as MutationResult
from dex_connectors.sdk import MutationStep as MutationStep
from dex_connectors.sdk import MutationStepConfig as MutationStepConfig
from dex_connectors.sdk import QueryResult as QueryResult
from dex_connectors.sdk import QueryStep as QueryStep
from dex_connectors.sdk import QueryStepConfig as QueryStepConfig
from dex_connectors.sdk import StepAnnotations as StepAnnotations

from ._generated.steps import StepInput as StepInput
from ._generated.steps import new_answer_callback_query_step as new_answer_callback_query_step
from ._generated.steps import new_answer_inline_query_step as new_answer_inline_query_step
from ._generated.steps import new_delete_message_step as new_delete_message_step
from ._generated.steps import new_edit_message_text_step as new_edit_message_text_step
from ._generated.steps import new_get_chat_administrators_step as new_get_chat_administrators_step
from ._generated.steps import new_get_chat_member_step as new_get_chat_member_step
from ._generated.steps import new_get_chat_step as new_get_chat_step
from ._generated.steps import new_get_file_step as new_get_file_step
from ._generated.steps import new_leave_chat_step as new_leave_chat_step
from ._generated.steps import new_pin_chat_message_step as new_pin_chat_message_step
from ._generated.steps import new_send_animation_step as new_send_animation_step
from ._generated.steps import new_send_audio_step as new_send_audio_step
from ._generated.steps import new_send_chat_action_step as new_send_chat_action_step
from ._generated.steps import new_send_document_step as new_send_document_step
from ._generated.steps import new_send_location_step as new_send_location_step
from ._generated.steps import new_send_media_group_step as new_send_media_group_step
from ._generated.steps import new_send_message_step as new_send_message_step
from ._generated.steps import new_send_photo_step as new_send_photo_step
from ._generated.steps import new_send_sticker_step as new_send_sticker_step
from ._generated.steps import new_send_video_step as new_send_video_step
from ._generated.steps import new_set_chat_description_step as new_set_chat_description_step
from ._generated.steps import new_set_chat_title_step as new_set_chat_title_step
from ._generated.steps import new_unpin_chat_message_step as new_unpin_chat_message_step
from .connection import Connection as Connection
from .models import Chat as Chat
from .models import GetChatInput as GetChatInput
from .models import SendMessageInput as SendMessageInput
from .models import SentMessage as SentMessage

BranchTarget = TypeVar("BranchTarget")

new_get_chat_step.__doc__ = "Create the typed chat metadata Query Step."
new_send_message_step.__doc__ = "Create the typed single-dispatch text Mutation Step."
