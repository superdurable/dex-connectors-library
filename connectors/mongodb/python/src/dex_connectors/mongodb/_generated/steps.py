# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AggregateDocumentsInput, DocumentSet, FindDocumentsInput

StepInput = TypeVar("StepInput")

def new_find_documents_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], FindDocumentsInput],
    found: dex.StepTarget[QueryResult[DocumentSet]],
    truncated: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    defect: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DocumentSet]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, FindDocumentsInput, DocumentSet]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MongoDB Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MongoDB Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MongoDB Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if truncated is not None:
        branches["truncated"] = truncated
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
            operation=_bound_operation(connection, "find_documents"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_find_documents_step, '__module__', 'dex_connectors.mongodb.steps')

def new_aggregate_documents_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AggregateDocumentsInput],
    aggregated: dex.StepTarget[QueryResult[DocumentSet]],
    truncated: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    defect: dex.StepTarget[QueryResult[DocumentSet]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DocumentSet]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, AggregateDocumentsInput, DocumentSet]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("MongoDB Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("MongoDB Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("MongoDB Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "aggregated": aggregated,
    }
    if truncated is not None:
        branches["truncated"] = truncated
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
            operation=_bound_operation(connection, "aggregate_documents"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_aggregate_documents_step, '__module__', 'dex_connectors.mongodb.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
