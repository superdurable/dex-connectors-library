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
from ..models import DeleteFunctionInput, FunctionDetails, FunctionPage, FunctionWriteResult, GetFunctionInput, ListFunctionsInput, UpdateFunctionDescriptionInput

StepInput = TypeVar("StepInput")

def new_get_function_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFunctionInput],
    found: dex.StepTarget[QueryResult[FunctionDetails]],
    missing: dex.StepTarget[QueryResult[FunctionDetails]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[FunctionDetails]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FunctionDetails]] | None = None,
    defect: dex.StepTarget[QueryResult[FunctionDetails]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FunctionDetails]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetFunctionInput, FunctionDetails]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Lambda Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Lambda Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Lambda Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_function"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_function_step, '__module__', 'dex_connectors.amazon_lambda.steps')

def new_list_functions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFunctionsInput],
    listed: dex.StepTarget[QueryResult[FunctionPage]],
    provider_rejected: dex.StepTarget[QueryResult[FunctionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FunctionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[FunctionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FunctionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFunctionsInput, FunctionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Lambda Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Lambda Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Lambda Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_functions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_functions_step, '__module__', 'dex_connectors.amazon_lambda.steps')

def new_update_function_description_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateFunctionDescriptionInput],
    updated: dex.StepTarget[MutationResult[FunctionDetails]],
    missing: dex.StepTarget[MutationResult[FunctionDetails]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[FunctionDetails]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[FunctionDetails]] | None = None,
    defect: dex.StepTarget[MutationResult[FunctionDetails]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FunctionDetails]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, UpdateFunctionDescriptionInput, FunctionDetails]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Lambda Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Lambda Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Lambda Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "update_function_description"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_function_description_step, '__module__', 'dex_connectors.amazon_lambda.steps')

def new_delete_function_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteFunctionInput],
    deleted: dex.StepTarget[MutationResult[FunctionWriteResult]],
    provider_rejected: dex.StepTarget[MutationResult[FunctionWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[FunctionWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FunctionWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, DeleteFunctionInput, FunctionWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Lambda Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Lambda Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Lambda Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_function"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_function_step, '__module__', 'dex_connectors.amazon_lambda.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
