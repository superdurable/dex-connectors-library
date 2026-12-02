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
from ..models import Dataset, DatasetsPage, GetDatasetInput, GetQueryResultsInput, GetTableInput, ListDatasetsInput, ListTableRowsInput, ListTablesInput, QueryResultsPage, RunReadQueryInput, Table, TableRowsPage, TablesPage

StepInput = TypeVar("StepInput")

def new_get_dataset_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDatasetInput],
    found: dex.StepTarget[QueryResult[Dataset]],
    not_found: dex.StepTarget[QueryResult[Dataset]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Dataset]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Dataset]] | None = None,
    defect: dex.StepTarget[QueryResult[Dataset]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Dataset]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDatasetInput, Dataset]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google BigQuery Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google BigQuery Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google BigQuery Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_dataset"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_dataset_step, '__module__', 'dex_connectors.google_bigquery.steps')

def new_list_tables_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTablesInput],
    listed: dex.StepTarget[QueryResult[TablesPage]],
    not_found: dex.StepTarget[QueryResult[TablesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TablesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TablesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TablesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TablesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTablesInput, TablesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google BigQuery Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google BigQuery Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google BigQuery Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_tables"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_tables_step, '__module__', 'dex_connectors.google_bigquery.steps')

def new_get_table_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTableInput],
    found: dex.StepTarget[QueryResult[Table]],
    not_found: dex.StepTarget[QueryResult[Table]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Table]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Table]] | None = None,
    defect: dex.StepTarget[QueryResult[Table]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Table]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTableInput, Table]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google BigQuery Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google BigQuery Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google BigQuery Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_table"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_table_step, '__module__', 'dex_connectors.google_bigquery.steps')

def new_list_table_rows_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTableRowsInput],
    listed: dex.StepTarget[QueryResult[TableRowsPage]],
    not_found: dex.StepTarget[QueryResult[TableRowsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TableRowsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TableRowsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TableRowsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TableRowsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTableRowsInput, TableRowsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google BigQuery Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google BigQuery Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google BigQuery Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_table_rows"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_table_rows_step, '__module__', 'dex_connectors.google_bigquery.steps')

def new_run_read_query_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RunReadQueryInput],
    completed: dex.StepTarget[QueryResult[QueryResultsPage]],
    pending: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QueryResultsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, RunReadQueryInput, QueryResultsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google BigQuery Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google BigQuery Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google BigQuery Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "completed": completed,
    }
    if pending is not None:
        branches["pending"] = pending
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
            operation=_bound_operation(connection, "run_read_query"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_run_read_query_step, '__module__', 'dex_connectors.google_bigquery.steps')

def new_get_query_results_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetQueryResultsInput],
    completed: dex.StepTarget[QueryResult[QueryResultsPage]],
    pending: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    not_found: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[QueryResultsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[QueryResultsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetQueryResultsInput, QueryResultsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google BigQuery Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google BigQuery Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google BigQuery Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "completed": completed,
    }
    if pending is not None:
        branches["pending"] = pending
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
            operation=_bound_operation(connection, "get_query_results"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_query_results_step, '__module__', 'dex_connectors.google_bigquery.steps')

def new_list_datasets_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDatasetsInput],
    listed: dex.StepTarget[QueryResult[DatasetsPage]],
    provider_rejected: dex.StepTarget[QueryResult[DatasetsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DatasetsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DatasetsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DatasetsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDatasetsInput, DatasetsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google BigQuery Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google BigQuery Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google BigQuery Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_datasets"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_datasets_step, '__module__', 'dex_connectors.google_bigquery.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
