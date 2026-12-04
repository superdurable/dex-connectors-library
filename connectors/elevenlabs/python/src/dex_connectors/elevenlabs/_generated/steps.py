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
from ..models import CreateSpeechInput, CreateSpeechOutput, DeletedHistoryItem, DeletedVoice, EditVoiceMetadataInput, EditedVoiceMetadata, GetVoiceInput, HistoryItemIdentityInput, HistoryItemMetadata, HistoryItemsPage, ListHistoryItemsInput, ListModelsInput, ListVoicesInput, ListVoicesOutput, ModelsList, UpdateVoiceSettingsInput, UpdatedVoiceSettings, Voice

StepInput = TypeVar("StepInput")

def new_list_voices_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListVoicesInput],
    listed: dex.StepTarget[QueryResult[ListVoicesOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListVoicesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListVoicesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListVoicesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListVoicesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListVoicesInput, ListVoicesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_voices"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_voices_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_create_speech_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSpeechInput],
    created: dex.StepTarget[QueryResult[CreateSpeechOutput]],
    provider_rejected: dex.StepTarget[QueryResult[CreateSpeechOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CreateSpeechOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[CreateSpeechOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CreateSpeechOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, CreateSpeechInput, CreateSpeechOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_speech"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_speech_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_list_models_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListModelsInput],
    listed: dex.StepTarget[QueryResult[ModelsList]],
    provider_rejected: dex.StepTarget[QueryResult[ModelsList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ModelsList]] | None = None,
    defect: dex.StepTarget[QueryResult[ModelsList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ModelsList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListModelsInput, ModelsList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_models"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_models_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_list_history_items_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListHistoryItemsInput],
    listed: dex.StepTarget[QueryResult[HistoryItemsPage]],
    provider_rejected: dex.StepTarget[QueryResult[HistoryItemsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[HistoryItemsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[HistoryItemsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[HistoryItemsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListHistoryItemsInput, HistoryItemsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_history_items"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_history_items_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_get_history_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], HistoryItemIdentityInput],
    found: dex.StepTarget[QueryResult[HistoryItemMetadata]],
    not_found: dex.StepTarget[QueryResult[HistoryItemMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[HistoryItemMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[HistoryItemMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[HistoryItemMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[HistoryItemMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, HistoryItemIdentityInput, HistoryItemMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_history_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_history_item_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_delete_history_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], HistoryItemIdentityInput],
    deleted: dex.StepTarget[MutationResult[DeletedHistoryItem]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedHistoryItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedHistoryItem]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedHistoryItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedHistoryItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, HistoryItemIdentityInput, DeletedHistoryItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_history_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_history_item_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_get_voice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetVoiceInput],
    found: dex.StepTarget[QueryResult[Voice]],
    not_found: dex.StepTarget[QueryResult[Voice]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Voice]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Voice]] | None = None,
    defect: dex.StepTarget[QueryResult[Voice]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Voice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetVoiceInput, Voice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_voice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_voice_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_edit_voice_metadata_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], EditVoiceMetadataInput],
    edited: dex.StepTarget[MutationResult[EditedVoiceMetadata]],
    not_found: dex.StepTarget[MutationResult[EditedVoiceMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EditedVoiceMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EditedVoiceMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EditedVoiceMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EditedVoiceMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, EditVoiceMetadataInput, EditedVoiceMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "edited": edited,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "edit_voice_metadata"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_edit_voice_metadata_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_delete_voice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetVoiceInput],
    deleted: dex.StepTarget[MutationResult[DeletedVoice]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedVoice]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedVoice]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedVoice]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedVoice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetVoiceInput, DeletedVoice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_voice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_voice_step, '__module__', 'dex_connectors.elevenlabs.steps')

def new_update_voice_settings_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateVoiceSettingsInput],
    updated: dex.StepTarget[MutationResult[UpdatedVoiceSettings]],
    not_found: dex.StepTarget[MutationResult[UpdatedVoiceSettings]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdatedVoiceSettings]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdatedVoiceSettings]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdatedVoiceSettings]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateVoiceSettingsInput, UpdatedVoiceSettings]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ElevenLabs Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ElevenLabs Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ElevenLabs Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_voice_settings"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_voice_settings_step, '__module__', 'dex_connectors.elevenlabs.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
