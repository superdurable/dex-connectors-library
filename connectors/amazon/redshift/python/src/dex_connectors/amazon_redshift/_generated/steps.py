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
from ..models import CancelStatementInput, DescribeStatementInput, ExecuteStatementInput, GetStatementResultInput, ListStatementsInput, StatementCancellation, StatementIdentity, StatementPage, StatementResultPage, StatementStatus

StepInput = TypeVar("StepInput")

def new_get_statement_result_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetStatementResultInput],
    fetched: dex.StepTarget[QueryResult[StatementResultPage]],
    missing: dex.StepTarget[QueryResult[StatementResultPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[StatementResultPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[StatementResultPage]] | None = None,
    defect: dex.StepTarget[QueryResult[StatementResultPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[StatementResultPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetStatementResultInput, StatementResultPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Redshift Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Redshift Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Redshift Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "fetched": fetched,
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
            operation=_bound_operation(connection, "get_statement_result"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_statement_result_step, '__module__', 'dex_connectors.amazon_redshift.steps')

def new_execute_statement_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ExecuteStatementInput],
    submitted: dex.StepTarget[MutationResult[StatementIdentity]],
    provider_rejected: dex.StepTarget[MutationResult[StatementIdentity]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[StatementIdentity]] | None = None,
    defect: dex.StepTarget[MutationResult[StatementIdentity]] | None = None,
    result_attribute: dex.Attribute[MutationResult[StatementIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ExecuteStatementInput, StatementIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Redshift Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Redshift Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Redshift Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "submitted": submitted,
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
            operation=_bound_operation(connection, "execute_statement"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_execute_statement_step, '__module__', 'dex_connectors.amazon_redshift.steps')

def new_describe_statement_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DescribeStatementInput],
    described: dex.StepTarget[QueryResult[StatementStatus]],
    missing: dex.StepTarget[QueryResult[StatementStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[StatementStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[StatementStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[StatementStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[StatementStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, DescribeStatementInput, StatementStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Redshift Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Redshift Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Redshift Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "described": described,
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
            operation=_bound_operation(connection, "describe_statement"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_describe_statement_step, '__module__', 'dex_connectors.amazon_redshift.steps')

def new_list_statements_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListStatementsInput],
    listed: dex.StepTarget[QueryResult[StatementPage]],
    provider_rejected: dex.StepTarget[QueryResult[StatementPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[StatementPage]] | None = None,
    defect: dex.StepTarget[QueryResult[StatementPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[StatementPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListStatementsInput, StatementPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Redshift Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Redshift Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Redshift Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_statements"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_statements_step, '__module__', 'dex_connectors.amazon_redshift.steps')

def new_cancel_statement_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelStatementInput],
    canceled: dex.StepTarget[MutationResult[StatementCancellation]],
    not_canceled: dex.StepTarget[MutationResult[StatementCancellation]] | None = None,
    missing: dex.StepTarget[MutationResult[StatementCancellation]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[StatementCancellation]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[StatementCancellation]] | None = None,
    defect: dex.StepTarget[MutationResult[StatementCancellation]] | None = None,
    result_attribute: dex.Attribute[MutationResult[StatementCancellation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CancelStatementInput, StatementCancellation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Amazon Redshift Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Amazon Redshift Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Amazon Redshift Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "canceled": canceled,
    }
    if not_canceled is not None:
        branches["notCanceled"] = not_canceled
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
            operation=_bound_operation(connection, "cancel_statement"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_statement_step, '__module__', 'dex_connectors.amazon_redshift.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
