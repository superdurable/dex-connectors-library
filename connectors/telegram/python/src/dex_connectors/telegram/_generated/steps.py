# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AnswerCallbackQueryInput, AnswerInlineQueryInput, AnsweredQuery, Chat, ChatActionResult, ChatAdministrators, ChatMemberSummary, EditMessageTextInput, GetChatInput, GetChatMemberInput, GetFileInput, MessageActionResult, MessageReferenceInput, SendAnimationInput, SendAudioInput, SendChatActionInput, SendDocumentInput, SendLocationInput, SendMediaGroupInput, SendMessageInput, SendPhotoInput, SendStickerInput, SendVideoInput, SentMessage, SentMessages, SetChatDescriptionInput, SetChatTitleInput, TelegramFile

StepInput = TypeVar("StepInput")

def new_edit_message_text_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], EditMessageTextInput],
    edited: dex.StepTarget[MutationResult[MessageActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[MessageActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, EditMessageTextInput, MessageActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "edited": edited,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "edit_message_text"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_edit_message_text_step, '__module__', 'dex_connectors.telegram.steps')

def new_delete_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], MessageReferenceInput],
    deleted: dex.StepTarget[MutationResult[MessageActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[MessageActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, MessageReferenceInput, MessageActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_message_step, '__module__', 'dex_connectors.telegram.steps')

def new_pin_chat_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], MessageReferenceInput],
    pinned: dex.StepTarget[MutationResult[MessageActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[MessageActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, MessageReferenceInput, MessageActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "pinned": pinned,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "pin_chat_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_pin_chat_message_step, '__module__', 'dex_connectors.telegram.steps')

def new_unpin_chat_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], MessageReferenceInput],
    unpinned: dex.StepTarget[MutationResult[MessageActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[MessageActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[MessageActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, MessageReferenceInput, MessageActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unpinned": unpinned,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "unpin_chat_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unpin_chat_message_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_chat_action_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendChatActionInput],
    sent: dex.StepTarget[MutationResult[ChatActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChatActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendChatActionInput, ChatActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_chat_action"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_send_chat_action_step, '__module__', 'dex_connectors.telegram.steps')

def new_answer_callback_query_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AnswerCallbackQueryInput],
    answered: dex.StepTarget[MutationResult[AnsweredQuery]],
    provider_rejected: dex.StepTarget[MutationResult[AnsweredQuery]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AnsweredQuery]] | None = None,
    defect: dex.StepTarget[MutationResult[AnsweredQuery]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AnsweredQuery]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AnswerCallbackQueryInput, AnsweredQuery]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "answered": answered,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "answer_callback_query"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_answer_callback_query_step, '__module__', 'dex_connectors.telegram.steps')

def new_answer_inline_query_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AnswerInlineQueryInput],
    answered: dex.StepTarget[MutationResult[AnsweredQuery]],
    provider_rejected: dex.StepTarget[MutationResult[AnsweredQuery]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AnsweredQuery]] | None = None,
    defect: dex.StepTarget[MutationResult[AnsweredQuery]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AnsweredQuery]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AnswerInlineQueryInput, AnsweredQuery]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "answered": answered,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "answer_inline_query"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_answer_inline_query_step, '__module__', 'dex_connectors.telegram.steps')

def new_get_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFileInput],
    found: dex.StepTarget[QueryResult[TelegramFile]],
    not_found: dex.StepTarget[QueryResult[TelegramFile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TelegramFile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TelegramFile]] | None = None,
    defect: dex.StepTarget[QueryResult[TelegramFile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TelegramFile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetFileInput, TelegramFile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_file_step, '__module__', 'dex_connectors.telegram.steps')

def new_get_chat_administrators_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetChatInput],
    found: dex.StepTarget[QueryResult[ChatAdministrators]],
    provider_rejected: dex.StepTarget[QueryResult[ChatAdministrators]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ChatAdministrators]] | None = None,
    defect: dex.StepTarget[QueryResult[ChatAdministrators]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ChatAdministrators]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetChatInput, ChatAdministrators]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_chat_administrators"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_chat_administrators_step, '__module__', 'dex_connectors.telegram.steps')

def new_get_chat_member_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetChatMemberInput],
    found: dex.StepTarget[QueryResult[ChatMemberSummary]],
    not_found: dex.StepTarget[QueryResult[ChatMemberSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ChatMemberSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ChatMemberSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ChatMemberSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ChatMemberSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetChatMemberInput, ChatMemberSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_chat_member"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_chat_member_step, '__module__', 'dex_connectors.telegram.steps')

def new_leave_chat_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetChatInput],
    left: dex.StepTarget[MutationResult[ChatActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChatActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetChatInput, ChatActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "left": left,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "leave_chat"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_leave_chat_step, '__module__', 'dex_connectors.telegram.steps')

def new_set_chat_description_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetChatDescriptionInput],
    updated: dex.StepTarget[MutationResult[ChatActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChatActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetChatDescriptionInput, ChatActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "set_chat_description"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_chat_description_step, '__module__', 'dex_connectors.telegram.steps')

def new_set_chat_title_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetChatTitleInput],
    updated: dex.StepTarget[MutationResult[ChatActionResult]],
    provider_rejected: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    defect: dex.StepTarget[MutationResult[ChatActionResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ChatActionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetChatTitleInput, ChatActionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "set_chat_title"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_chat_title_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_animation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendAnimationInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendAnimationInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_animation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_animation_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_audio_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendAudioInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendAudioInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_audio"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_audio_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_document_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendDocumentInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendDocumentInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_document"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_document_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_photo_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendPhotoInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendPhotoInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_photo"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_photo_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_sticker_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendStickerInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendStickerInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_sticker"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_sticker_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_video_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendVideoInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendVideoInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_video"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_video_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_location_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendLocationInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendLocationInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_location"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_location_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_media_group_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendMediaGroupInput],
    sent: dex.StepTarget[MutationResult[SentMessages]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessages]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessages]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessages]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessages]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendMediaGroupInput, SentMessages]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_media_group"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_media_group_step, '__module__', 'dex_connectors.telegram.steps')

def new_send_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendMessageInput],
    sent: dex.StepTarget[MutationResult[SentMessage]],
    provider_rejected: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    defect: dex.StepTarget[MutationResult[SentMessage]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentMessage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendMessageInput, SentMessage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_message_step, '__module__', 'dex_connectors.telegram.steps')

def new_get_chat_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetChatInput],
    found: dex.StepTarget[QueryResult[Chat]],
    not_found: dex.StepTarget[QueryResult[Chat]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Chat]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Chat]] | None = None,
    defect: dex.StepTarget[QueryResult[Chat]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Chat]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetChatInput, Chat]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Telegram Bot Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Telegram Bot Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Telegram Bot Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_chat"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_chat_step, '__module__', 'dex_connectors.telegram.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
