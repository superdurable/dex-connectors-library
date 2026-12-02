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
from ..models import ActiveUserCounts, ActiveUserCountsInput, ChartResult, GetUserActivityInput, IdentifiedUser, IdentifyUserInput, QueryChartInput, SearchUsersInput, TrackEventInput, TrackedEvent, UnsetUserPropertyInput, UserActivity, UserSearchPage

StepInput = TypeVar("StepInput")

def new_query_chart_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], QueryChartInput],
    found: dex.StepTarget[QueryResult[ChartResult]],
    missing: dex.StepTarget[QueryResult[ChartResult]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ChartResult]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ChartResult]] | None = None,
    defect: dex.StepTarget[QueryResult[ChartResult]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ChartResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, QueryChartInput, ChartResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amplitude Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amplitude Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amplitude Step annotations must be strings")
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
            operation=_bound_operation(connection, "query_chart"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_query_chart_step, '__module__', 'dex_connectors.amplitude.steps')

def new_get_active_user_counts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ActiveUserCountsInput],
    counted: dex.StepTarget[QueryResult[ActiveUserCounts]],
    provider_rejected: dex.StepTarget[QueryResult[ActiveUserCounts]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ActiveUserCounts]] | None = None,
    defect: dex.StepTarget[QueryResult[ActiveUserCounts]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ActiveUserCounts]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ActiveUserCountsInput, ActiveUserCounts]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amplitude Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amplitude Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amplitude Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "counted": counted,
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
            operation=_bound_operation(connection, "get_active_user_counts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_active_user_counts_step, '__module__', 'dex_connectors.amplitude.steps')

def new_get_user_activity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserActivityInput],
    found: dex.StepTarget[QueryResult[UserActivity]],
    missing: dex.StepTarget[QueryResult[UserActivity]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[UserActivity]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserActivity]] | None = None,
    defect: dex.StepTarget[QueryResult[UserActivity]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserActivity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserActivityInput, UserActivity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amplitude Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amplitude Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amplitude Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_user_activity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_activity_step, '__module__', 'dex_connectors.amplitude.steps')

def new_unset_user_property_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UnsetUserPropertyInput],
    unset: dex.StepTarget[MutationResult[IdentifiedUser]],
    provider_rejected: dex.StepTarget[MutationResult[IdentifiedUser]] | None = None,
    defect: dex.StepTarget[MutationResult[IdentifiedUser]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IdentifiedUser]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UnsetUserPropertyInput, IdentifiedUser]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amplitude Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amplitude Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amplitude Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unset": unset,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "unset_user_property"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_unset_user_property_step, '__module__', 'dex_connectors.amplitude.steps')

def new_track_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], TrackEventInput],
    tracked: dex.StepTarget[MutationResult[TrackedEvent]],
    provider_rejected: dex.StepTarget[MutationResult[TrackedEvent]] | None = None,
    defect: dex.StepTarget[MutationResult[TrackedEvent]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TrackedEvent]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, TrackEventInput, TrackedEvent]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amplitude Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amplitude Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amplitude Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "tracked": tracked,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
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

setattr(new_track_event_step, '__module__', 'dex_connectors.amplitude.steps')

def new_identify_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], IdentifyUserInput],
    identified: dex.StepTarget[MutationResult[IdentifiedUser]],
    provider_rejected: dex.StepTarget[MutationResult[IdentifiedUser]] | None = None,
    defect: dex.StepTarget[MutationResult[IdentifiedUser]] | None = None,
    result_attribute: dex.Attribute[MutationResult[IdentifiedUser]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, IdentifyUserInput, IdentifiedUser]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amplitude Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amplitude Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amplitude Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "identified": identified,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "identify_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_identify_user_step, '__module__', 'dex_connectors.amplitude.steps')

def new_search_users_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchUsersInput],
    searched: dex.StepTarget[QueryResult[UserSearchPage]],
    provider_rejected: dex.StepTarget[QueryResult[UserSearchPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[UserSearchPage]] | None = None,
    defect: dex.StepTarget[QueryResult[UserSearchPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[UserSearchPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchUsersInput, UserSearchPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amplitude Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amplitude Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amplitude Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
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
            operation=_bound_operation(connection, "search_users"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_users_step, '__module__', 'dex_connectors.amplitude.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
