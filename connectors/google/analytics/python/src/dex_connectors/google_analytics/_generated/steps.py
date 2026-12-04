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
from ..models import AudiencesPage, DataStreamsPage, GetPropertyInput, ListAudiencesInput, ListDataStreamsInput, ListPropertiesInput, PropertiesPage, Property, ReportPage, RunRealtimeReportInput, RunReportInput

StepInput = TypeVar("StepInput")

def new_run_report_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RunReportInput],
    reported: dex.StepTarget[QueryResult[ReportPage]],
    provider_rejected: dex.StepTarget[QueryResult[ReportPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ReportPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ReportPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ReportPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, RunReportInput, ReportPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Analytics 4 Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Analytics 4 Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Analytics 4 Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "reported": reported,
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
            operation=_bound_operation(connection, "run_report"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_run_report_step, '__module__', 'dex_connectors.google_analytics.steps')

def new_get_property_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPropertyInput],
    found: dex.StepTarget[QueryResult[Property]],
    not_found: dex.StepTarget[QueryResult[Property]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Property]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Property]] | None = None,
    defect: dex.StepTarget[QueryResult[Property]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Property]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPropertyInput, Property]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Analytics 4 Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Analytics 4 Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Analytics 4 Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_property"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_property_step, '__module__', 'dex_connectors.google_analytics.steps')

def new_list_audiences_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAudiencesInput],
    listed: dex.StepTarget[QueryResult[AudiencesPage]],
    provider_rejected: dex.StepTarget[QueryResult[AudiencesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AudiencesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AudiencesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AudiencesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAudiencesInput, AudiencesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Analytics 4 Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Analytics 4 Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Analytics 4 Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_audiences"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_audiences_step, '__module__', 'dex_connectors.google_analytics.steps')

def new_list_properties_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPropertiesInput],
    listed: dex.StepTarget[QueryResult[PropertiesPage]],
    provider_rejected: dex.StepTarget[QueryResult[PropertiesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PropertiesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PropertiesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PropertiesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPropertiesInput, PropertiesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Analytics 4 Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Analytics 4 Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Analytics 4 Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_properties"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_properties_step, '__module__', 'dex_connectors.google_analytics.steps')

def new_list_data_streams_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDataStreamsInput],
    listed: dex.StepTarget[QueryResult[DataStreamsPage]],
    provider_rejected: dex.StepTarget[QueryResult[DataStreamsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DataStreamsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DataStreamsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DataStreamsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDataStreamsInput, DataStreamsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Analytics 4 Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Analytics 4 Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Analytics 4 Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_data_streams"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_data_streams_step, '__module__', 'dex_connectors.google_analytics.steps')

def new_run_realtime_report_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RunRealtimeReportInput],
    reported: dex.StepTarget[QueryResult[ReportPage]],
    provider_rejected: dex.StepTarget[QueryResult[ReportPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ReportPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ReportPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ReportPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, RunRealtimeReportInput, ReportPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Analytics 4 Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Analytics 4 Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Analytics 4 Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "reported": reported,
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
            operation=_bound_operation(connection, "run_realtime_report"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_run_realtime_report_step, '__module__', 'dex_connectors.google_analytics.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
