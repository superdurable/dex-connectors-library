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
from ..models import DeleteUserInput, GetUserByIDInput, GetUserInput, SubscribeUserToListInput, TrackEventInput, UnsubscribeUserFromListInput, UpsertUserInput, UserIdentity, UserWriteResult

StepInput = TypeVar("StepInput")

def new_get_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserInput],
    found: dex.StepTarget[QueryResult[UserIdentity]],
    not_found: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    defect: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserInput, UserIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Iterable Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Iterable Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Iterable Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_step, '__module__', 'dex_connectors.iterable.steps')

def new_get_user_by_id_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserByIDInput],
    found: dex.StepTarget[QueryResult[UserIdentity]],
    not_found: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    defect: dex.StepTarget[QueryResult[UserIdentity]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserByIDInput, UserIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Iterable Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Iterable Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Iterable Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_user_by_id"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_by_id_step, '__module__', 'dex_connectors.iterable.steps')

def new_track_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TrackEventInput],
    tracked: dex.StepTarget[MutationResult[UserWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UserWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, TrackEventInput, UserWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Iterable Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Iterable Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Iterable Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "tracked": tracked,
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
            operation=_bound_operation(connection, "track_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_track_event_step, '__module__', 'dex_connectors.iterable.steps')

def new_subscribe_user_to_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscribeUserToListInput],
    subscribed: dex.StepTarget[MutationResult[UserWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UserWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, SubscribeUserToListInput, UserWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Iterable Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Iterable Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Iterable Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "subscribed": subscribed,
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
            operation=_bound_operation(connection, "subscribe_user_to_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_subscribe_user_to_list_step, '__module__', 'dex_connectors.iterable.steps')

def new_unsubscribe_user_from_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UnsubscribeUserFromListInput],
    unsubscribed: dex.StepTarget[MutationResult[UserWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UserWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, UnsubscribeUserFromListInput, UserWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Iterable Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Iterable Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Iterable Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unsubscribed": unsubscribed,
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
            operation=_bound_operation(connection, "unsubscribe_user_from_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unsubscribe_user_from_list_step, '__module__', 'dex_connectors.iterable.steps')

def new_upsert_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertUserInput],
    updated: dex.StepTarget[MutationResult[UserWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UserWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, UpsertUserInput, UserWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Iterable Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Iterable Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Iterable Step annotations must be strings")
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
            operation=_bound_operation(connection, "upsert_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_user_step, '__module__', 'dex_connectors.iterable.steps')

def new_delete_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteUserInput],
    deleted: dex.StepTarget[MutationResult[UserWriteResult]],
    not_found: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[UserWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UserWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, DeleteUserInput, UserWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Iterable Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Iterable Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Iterable Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_user_step, '__module__', 'dex_connectors.iterable.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
