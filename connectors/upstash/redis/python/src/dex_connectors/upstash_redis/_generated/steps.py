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
from ..models import DatabaseInfo, DeleteKeyInput, GetInfoInput, GetKeyInput, GetListLengthInput, KeyDeletion, KeyList, KeyLookup, KeyWrite, ListKeysInput, ListLength, ListPush, MessagePublication, PublishMessageInput, PushListItemInput, SetKeyInput

StepInput = TypeVar("StepInput")

def new_get_key_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetKeyInput],
    found: dex.StepTarget[QueryResult[KeyLookup]],
    missing: dex.StepTarget[QueryResult[KeyLookup]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[KeyLookup]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[KeyLookup]] | None = None,
    defect: dex.StepTarget[QueryResult[KeyLookup]] | None = None,
    result_attribute: dex.Attribute[QueryResult[KeyLookup]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetKeyInput, KeyLookup]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_key"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_key_step, '__module__', 'dex_connectors.upstash_redis.steps')

def new_set_key_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetKeyInput],
    set: dex.StepTarget[MutationResult[KeyWrite]],
    provider_rejected: dex.StepTarget[MutationResult[KeyWrite]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[KeyWrite]] | None = None,
    defect: dex.StepTarget[MutationResult[KeyWrite]] | None = None,
    result_attribute: dex.Attribute[MutationResult[KeyWrite]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetKeyInput, KeyWrite]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or {*annotations} != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "set": set,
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
            operation=_bound_operation(connection, "set_key"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_key_step, '__module__', 'dex_connectors.upstash_redis.steps')

def new_delete_key_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteKeyInput],
    deleted: dex.StepTarget[MutationResult[KeyDeletion]],
    provider_rejected: dex.StepTarget[MutationResult[KeyDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[KeyDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[KeyDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[KeyDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteKeyInput, KeyDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_key"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_key_step, '__module__', 'dex_connectors.upstash_redis.steps')

def new_list_keys_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListKeysInput],
    listed: dex.StepTarget[QueryResult[KeyList]],
    provider_rejected: dex.StepTarget[QueryResult[KeyList]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[KeyList]] | None = None,
    defect: dex.StepTarget[QueryResult[KeyList]] | None = None,
    result_attribute: dex.Attribute[QueryResult[KeyList]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListKeysInput, KeyList]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_keys"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_keys_step, '__module__', 'dex_connectors.upstash_redis.steps')

def new_get_list_length_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetListLengthInput],
    found: dex.StepTarget[QueryResult[ListLength]],
    provider_rejected: dex.StepTarget[QueryResult[ListLength]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListLength]] | None = None,
    defect: dex.StepTarget[QueryResult[ListLength]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListLength]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetListLengthInput, ListLength]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_list_length"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_list_length_step, '__module__', 'dex_connectors.upstash_redis.steps')

def new_get_info_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInfoInput],
    found: dex.StepTarget[QueryResult[DatabaseInfo]],
    provider_rejected: dex.StepTarget[QueryResult[DatabaseInfo]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DatabaseInfo]] | None = None,
    defect: dex.StepTarget[QueryResult[DatabaseInfo]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DatabaseInfo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInfoInput, DatabaseInfo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_info"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_info_step, '__module__', 'dex_connectors.upstash_redis.steps')

def new_push_list_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PushListItemInput],
    pushed: dex.StepTarget[MutationResult[ListPush]],
    provider_rejected: dex.StepTarget[MutationResult[ListPush]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ListPush]] | None = None,
    defect: dex.StepTarget[MutationResult[ListPush]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ListPush]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PushListItemInput, ListPush]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "pushed": pushed,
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
            operation=_bound_operation(connection, "push_list_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_push_list_item_step, '__module__', 'dex_connectors.upstash_redis.steps')

def new_publish_message_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PublishMessageInput],
    published: dex.StepTarget[MutationResult[MessagePublication]],
    provider_rejected: dex.StepTarget[MutationResult[MessagePublication]] | None = None,
    uncertain: dex.StepTarget[MutationResult[MessagePublication]] | None = None,
    defect: dex.StepTarget[MutationResult[MessagePublication]] | None = None,
    result_attribute: dex.Attribute[MutationResult[MessagePublication]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PublishMessageInput, MessagePublication]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Upstash Redis Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Upstash Redis Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Upstash Redis Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "published": published,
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
            operation=_bound_operation(connection, "publish_message"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_publish_message_step, '__module__', 'dex_connectors.upstash_redis.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
