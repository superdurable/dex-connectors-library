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
from ..models import GetLeadInput, LeadFormsPage, LeadMetadata, LeadsPage, ListLeadFormsInput, ListLeadsInput

StepInput = TypeVar("StepInput")

def new_list_lead_forms_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListLeadFormsInput],
    listed: dex.StepTarget[QueryResult[LeadFormsPage]],
    not_found: dex.StepTarget[QueryResult[LeadFormsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[LeadFormsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LeadFormsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[LeadFormsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LeadFormsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListLeadFormsInput, LeadFormsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Facebook Lead Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Facebook Lead Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Facebook Lead Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_lead_forms"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_lead_forms_step, '__module__', 'dex_connectors.meta_facebook_lead_ads.steps')

def new_get_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetLeadInput],
    found: dex.StepTarget[QueryResult[LeadMetadata]],
    not_found: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LeadMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetLeadInput, LeadMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Facebook Lead Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Facebook Lead Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Facebook Lead Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_lead_step, '__module__', 'dex_connectors.meta_facebook_lead_ads.steps')

def new_list_leads_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListLeadsInput],
    listed: dex.StepTarget[QueryResult[LeadsPage]],
    not_found: dex.StepTarget[QueryResult[LeadsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[LeadsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LeadsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[LeadsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LeadsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListLeadsInput, LeadsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Facebook Lead Ads Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Facebook Lead Ads Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Facebook Lead Ads Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_leads"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_leads_step, '__module__', 'dex_connectors.meta_facebook_lead_ads.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
