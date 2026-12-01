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
from ..models import GetSiteInput, GetSitemapInput, InspectURLInput, ListSitemapsInput, ListSitesInput, QuerySearchAnalyticsInput, SearchAnalyticsResult, Site, Sitemap, SitemapsPage, SitesPage, URLInspectionResult

StepInput = TypeVar("StepInput")

def new_get_site_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSiteInput],
    found: dex.StepTarget[QueryResult[Site]],
    not_found: dex.StepTarget[QueryResult[Site]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Site]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Site]] | None = None,
    defect: dex.StepTarget[QueryResult[Site]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Site]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSiteInput, Site]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Search Console Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Search Console Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Search Console Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_site"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_site_step, '__module__', 'dex_connectors.google_search_console.steps')

def new_query_search_analytics_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], QuerySearchAnalyticsInput],
    queried: dex.StepTarget[QueryResult[SearchAnalyticsResult]],
    not_found: dex.StepTarget[QueryResult[SearchAnalyticsResult]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SearchAnalyticsResult]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SearchAnalyticsResult]] | None = None,
    defect: dex.StepTarget[QueryResult[SearchAnalyticsResult]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SearchAnalyticsResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, QuerySearchAnalyticsInput, SearchAnalyticsResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Search Console Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Search Console Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Search Console Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "queried": queried,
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
            operation=_bound_operation(connection, "query_search_analytics"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_query_search_analytics_step, '__module__', 'dex_connectors.google_search_console.steps')

def new_list_sitemaps_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSitemapsInput],
    listed: dex.StepTarget[QueryResult[SitemapsPage]],
    not_found: dex.StepTarget[QueryResult[SitemapsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SitemapsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SitemapsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SitemapsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SitemapsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSitemapsInput, SitemapsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Search Console Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Search Console Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Search Console Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_sitemaps"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sitemaps_step, '__module__', 'dex_connectors.google_search_console.steps')

def new_get_sitemap_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSitemapInput],
    found: dex.StepTarget[QueryResult[Sitemap]],
    not_found: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    defect: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Sitemap]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSitemapInput, Sitemap]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Search Console Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Search Console Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Search Console Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_sitemap"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_sitemap_step, '__module__', 'dex_connectors.google_search_console.steps')

def new_inspect_url_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], InspectURLInput],
    inspected: dex.StepTarget[QueryResult[URLInspectionResult]],
    not_found: dex.StepTarget[QueryResult[URLInspectionResult]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[URLInspectionResult]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[URLInspectionResult]] | None = None,
    defect: dex.StepTarget[QueryResult[URLInspectionResult]] | None = None,
    result_attribute: dex.Attribute[QueryResult[URLInspectionResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, InspectURLInput, URLInspectionResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Search Console Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Search Console Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Search Console Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "inspected": inspected,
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
            operation=_bound_operation(connection, "inspect_url"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_inspect_url_step, '__module__', 'dex_connectors.google_search_console.steps')

def new_list_sites_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSitesInput],
    listed: dex.StepTarget[QueryResult[SitesPage]],
    provider_rejected: dex.StepTarget[QueryResult[SitesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SitesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SitesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SitesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSitesInput, SitesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Search Console Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Search Console Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Search Console Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_sites"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sites_step, '__module__', 'dex_connectors.google_search_console.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
