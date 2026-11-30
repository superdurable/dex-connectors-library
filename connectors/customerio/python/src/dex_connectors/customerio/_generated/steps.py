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
from ..models import CampaignMetrics, CampaignSummary, CampaignsPage, CustomerLookupPage, GetCampaignInput, GetCampaignMetricsInput, GetCustomersByEmailInput, ListCampaignsInput

StepInput = TypeVar("StepInput")

def new_get_customers_by_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCustomersByEmailInput],
    found: dex.StepTarget[QueryResult[CustomerLookupPage]],
    provider_rejected: dex.StepTarget[QueryResult[CustomerLookupPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomerLookupPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomerLookupPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomerLookupPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCustomersByEmailInput, CustomerLookupPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Customer.io Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Customer.io Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Customer.io Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_customers_by_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_customers_by_email_step, '__module__', 'dex_connectors.customerio.steps')

def new_get_campaign_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCampaignInput],
    found: dex.StepTarget[QueryResult[CampaignSummary]],
    not_found: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCampaignInput, CampaignSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Customer.io Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Customer.io Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Customer.io Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_campaign"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_campaign_step, '__module__', 'dex_connectors.customerio.steps')

def new_list_campaigns_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCampaignsInput],
    listed: dex.StepTarget[QueryResult[CampaignsPage]],
    provider_rejected: dex.StepTarget[QueryResult[CampaignsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCampaignsInput, CampaignsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Customer.io Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Customer.io Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Customer.io Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_campaigns"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_campaigns_step, '__module__', 'dex_connectors.customerio.steps')

def new_get_campaign_metrics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCampaignMetricsInput],
    found: dex.StepTarget[QueryResult[CampaignMetrics]],
    not_found: dex.StepTarget[QueryResult[CampaignMetrics]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CampaignMetrics]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CampaignMetrics]] | None = None,
    defect: dex.StepTarget[QueryResult[CampaignMetrics]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CampaignMetrics]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCampaignMetricsInput, CampaignMetrics]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Customer.io Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Customer.io Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Customer.io Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_campaign_metrics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_campaign_metrics_step, '__module__', 'dex_connectors.customerio.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
