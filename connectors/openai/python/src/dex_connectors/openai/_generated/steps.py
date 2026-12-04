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
from ..models import Conversation, ConversationIDRequest, CreateConversationRequest, CreateRequest, DeleteResponseRequest, DeletedResponse, FileIDRequest, FilePage, ListFilesRequest, Response, RetrieveRequest, UpdateConversationRequest

StepInput = TypeVar("StepInput")

def new_create_response_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateRequest],
    completed: dex.StepTarget[MutationResult[Response]],
    failed: dex.StepTarget[MutationResult[Response]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Response]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Response]] | None = None,
    defect: dex.StepTarget[MutationResult[Response]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Response]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateRequest, Response]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "completed": completed,
    }
    if failed is not None:
        branches["failed"] = failed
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
            operation=_bound_operation(connection, "create_response"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_response_step, '__module__', 'dex_connectors.openai.steps')

def new_retrieve_response_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RetrieveRequest],
    found: dex.StepTarget[QueryResult[Response]],
    not_found: dex.StepTarget[QueryResult[Response]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Response]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Response]] | None = None,
    defect: dex.StepTarget[QueryResult[Response]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Response]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, RetrieveRequest, Response]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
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
            operation=_bound_operation(connection, "retrieve_response"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_retrieve_response_step, '__module__', 'dex_connectors.openai.steps')

def new_delete_response_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteResponseRequest],
    deleted: dex.StepTarget[MutationResult[DeletedResponse]],
    not_found: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedResponse]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteResponseRequest, DeletedResponse]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_response"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_response_step, '__module__', 'dex_connectors.openai.steps')

def new_create_conversation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateConversationRequest],
    created: dex.StepTarget[MutationResult[Conversation]],
    provider_rejected: dex.StepTarget[MutationResult[Conversation]] | None = None,
    uncertain: dex.StepTarget[MutationResult[Conversation]] | None = None,
    defect: dex.StepTarget[MutationResult[Conversation]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Conversation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateConversationRequest, Conversation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_conversation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_conversation_step, '__module__', 'dex_connectors.openai.steps')

def new_retrieve_conversation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ConversationIDRequest],
    found: dex.StepTarget[QueryResult[Conversation]],
    not_found: dex.StepTarget[QueryResult[Conversation]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Conversation]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Conversation]] | None = None,
    defect: dex.StepTarget[QueryResult[Conversation]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Conversation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ConversationIDRequest, Conversation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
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
            operation=_bound_operation(connection, "retrieve_conversation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_retrieve_conversation_step, '__module__', 'dex_connectors.openai.steps')

def new_update_conversation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateConversationRequest],
    updated: dex.StepTarget[MutationResult[Conversation]],
    not_found: dex.StepTarget[MutationResult[Conversation]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Conversation]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Conversation]] | None = None,
    defect: dex.StepTarget[MutationResult[Conversation]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Conversation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateConversationRequest, Conversation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_conversation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_conversation_step, '__module__', 'dex_connectors.openai.steps')

def new_delete_conversation_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ConversationIDRequest],
    deleted: dex.StepTarget[MutationResult[DeletedResponse]],
    not_found: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedResponse]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ConversationIDRequest, DeletedResponse]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_conversation"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_conversation_step, '__module__', 'dex_connectors.openai.steps')

def new_list_files_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFilesRequest],
    found: dex.StepTarget[QueryResult[FilePage]],
    provider_rejected: dex.StepTarget[QueryResult[FilePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FilePage]] | None = None,
    defect: dex.StepTarget[QueryResult[FilePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FilePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFilesRequest, FilePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_files"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_files_step, '__module__', 'dex_connectors.openai.steps')

def new_delete_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], FileIDRequest],
    deleted: dex.StepTarget[MutationResult[DeletedResponse]],
    not_found: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedResponse]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedResponse]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, FileIDRequest, DeletedResponse]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("OpenAI Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("OpenAI Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("OpenAI Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_file_step, '__module__', 'dex_connectors.openai.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
