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
from ..models import CollectorMetadata, CollectorsPage, CreateCollectorInput, CreateSurveyInput, DeleteCollectorInput, DeleteCollectorOutput, DeleteResponseInput, DeleteResponseOutput, DeleteSurveyInput, DeleteSurveyOutput, GetCollectorInput, GetResponseInput, GetSurveyInput, ListCollectorsInput, ListResponsesInput, ListSurveysInput, ResponseIDsPage, ResponseMetadata, SurveyMetadata, SurveysPage, UpdateCollectorInput, UpdateSurveyInput

StepInput = TypeVar("StepInput")

def new_list_surveys_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSurveysInput],
    listed: dex.StepTarget[QueryResult[SurveysPage]],
    provider_rejected: dex.StepTarget[QueryResult[SurveysPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SurveysPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SurveysPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SurveysPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSurveysInput, SurveysPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_surveys"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_surveys_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_get_response_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetResponseInput],
    found: dex.StepTarget[QueryResult[ResponseMetadata]],
    not_found: dex.StepTarget[QueryResult[ResponseMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ResponseMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ResponseMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[ResponseMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ResponseMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetResponseInput, ResponseMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_response"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_response_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_get_survey_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSurveyInput],
    found: dex.StepTarget[QueryResult[SurveyMetadata]],
    not_found: dex.StepTarget[QueryResult[SurveyMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SurveyMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SurveyMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[SurveyMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SurveyMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSurveyInput, SurveyMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_survey"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_survey_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_create_survey_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSurveyInput],
    created: dex.StepTarget[MutationResult[SurveyMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[SurveyMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SurveyMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SurveyMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SurveyMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSurveyInput, SurveyMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_survey"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_survey_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_update_survey_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSurveyInput],
    updated: dex.StepTarget[MutationResult[SurveyMetadata]],
    not_found: dex.StepTarget[MutationResult[SurveyMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SurveyMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SurveyMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SurveyMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SurveyMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSurveyInput, SurveyMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_survey"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_survey_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_delete_survey_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSurveyInput],
    deleted: dex.StepTarget[MutationResult[DeleteSurveyOutput]],
    provider_rejected: dex.StepTarget[MutationResult[DeleteSurveyOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteSurveyOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteSurveyOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSurveyInput, DeleteSurveyOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_survey"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_survey_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_list_collectors_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCollectorsInput],
    listed: dex.StepTarget[QueryResult[CollectorsPage]],
    not_found: dex.StepTarget[QueryResult[CollectorsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CollectorsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CollectorsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CollectorsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CollectorsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCollectorsInput, CollectorsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_collectors"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_collectors_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_get_collector_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCollectorInput],
    found: dex.StepTarget[QueryResult[CollectorMetadata]],
    not_found: dex.StepTarget[QueryResult[CollectorMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CollectorMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CollectorMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[CollectorMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CollectorMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCollectorInput, CollectorMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_collector"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_collector_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_create_collector_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCollectorInput],
    created: dex.StepTarget[MutationResult[CollectorMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[CollectorMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CollectorMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CollectorMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CollectorMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCollectorInput, CollectorMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_collector"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_collector_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_update_collector_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCollectorInput],
    updated: dex.StepTarget[MutationResult[CollectorMetadata]],
    not_found: dex.StepTarget[MutationResult[CollectorMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CollectorMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CollectorMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CollectorMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CollectorMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCollectorInput, CollectorMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_collector"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_collector_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_delete_collector_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteCollectorInput],
    deleted: dex.StepTarget[MutationResult[DeleteCollectorOutput]],
    provider_rejected: dex.StepTarget[MutationResult[DeleteCollectorOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteCollectorOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteCollectorOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteCollectorInput, DeleteCollectorOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_collector"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_collector_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_list_responses_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListResponsesInput],
    listed: dex.StepTarget[QueryResult[ResponseIDsPage]],
    not_found: dex.StepTarget[QueryResult[ResponseIDsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ResponseIDsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ResponseIDsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ResponseIDsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ResponseIDsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListResponsesInput, ResponseIDsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_responses"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_responses_step, '__module__', 'dex_connectors.surveymonkey.steps')

def new_delete_response_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteResponseInput],
    deleted: dex.StepTarget[MutationResult[DeleteResponseOutput]],
    provider_rejected: dex.StepTarget[MutationResult[DeleteResponseOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteResponseOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteResponseOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteResponseInput, DeleteResponseOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("SurveyMonkey Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("SurveyMonkey Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("SurveyMonkey Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_response"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_response_step, '__module__', 'dex_connectors.surveymonkey.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
