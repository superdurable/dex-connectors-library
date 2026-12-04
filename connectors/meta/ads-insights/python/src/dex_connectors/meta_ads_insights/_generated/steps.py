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
from ..models import AdMetadata, GetAdInput, GetInsightsInput, InsightsPage, ListMarketingObjectsInput, MarketingObjectsPage

StepInput = TypeVar("StepInput")

def new_list_ads_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListMarketingObjectsInput],
    listed: dex.StepTarget[QueryResult[MarketingObjectsPage]],
    not_found: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[MarketingObjectsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListMarketingObjectsInput, MarketingObjectsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Meta Ads Insights Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Meta Ads Insights Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Meta Ads Insights Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ads"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ads_step, '__module__', 'dex_connectors.meta_ads_insights.steps')

def new_list_ad_sets_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListMarketingObjectsInput],
    listed: dex.StepTarget[QueryResult[MarketingObjectsPage]],
    not_found: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[MarketingObjectsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListMarketingObjectsInput, MarketingObjectsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Meta Ads Insights Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Meta Ads Insights Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Meta Ads Insights Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ad_sets"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ad_sets_step, '__module__', 'dex_connectors.meta_ads_insights.steps')

def new_list_campaigns_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListMarketingObjectsInput],
    listed: dex.StepTarget[QueryResult[MarketingObjectsPage]],
    not_found: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[MarketingObjectsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[MarketingObjectsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListMarketingObjectsInput, MarketingObjectsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Meta Ads Insights Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Meta Ads Insights Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Meta Ads Insights Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_campaigns"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_campaigns_step, '__module__', 'dex_connectors.meta_ads_insights.steps')

def new_get_insights_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInsightsInput],
    listed: dex.StepTarget[QueryResult[InsightsPage]],
    not_found: dex.StepTarget[QueryResult[InsightsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InsightsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InsightsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[InsightsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InsightsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInsightsInput, InsightsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Meta Ads Insights Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Meta Ads Insights Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Meta Ads Insights Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_insights"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_insights_step, '__module__', 'dex_connectors.meta_ads_insights.steps')

def new_get_ad_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAdInput],
    found: dex.StepTarget[QueryResult[AdMetadata]],
    not_found: dex.StepTarget[QueryResult[AdMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AdMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AdMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[AdMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AdMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAdInput, AdMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Meta Ads Insights Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Meta Ads Insights Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Meta Ads Insights Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ad"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ad_step, '__module__', 'dex_connectors.meta_ads_insights.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
