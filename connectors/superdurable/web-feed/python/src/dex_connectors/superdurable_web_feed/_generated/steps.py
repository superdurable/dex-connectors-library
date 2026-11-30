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
from ..models import DiscoverFeedsInput, DiscoveredFeeds, Feed, Page, PageMetadata, ReadFeedInput, ReadPageInput, ReadPageMetadataInput, ReadSitemapInput, Sitemap

StepInput = TypeVar("StepInput")

def new_read_feed_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ReadFeedInput],
    read: dex.StepTarget[QueryResult[Feed]],
    not_modified: dex.StepTarget[QueryResult[Feed]] | None = None,
    not_found: dex.StepTarget[QueryResult[Feed]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Feed]] | None = None,
    unreachable: dex.StepTarget[QueryResult[Feed]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Feed]] | None = None,
    defect: dex.StepTarget[QueryResult[Feed]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Feed]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ReadFeedInput, Feed]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Web Feeds Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Web Feeds Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Web Feeds Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "read": read,
    }
    if not_modified is not None:
        branches["notModified"] = not_modified
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if unreachable is not None:
        branches["unreachable"] = unreachable
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "read_feed"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_read_feed_step, '__module__', 'dex_connectors.superdurable_web_feed.steps')

def new_discover_feeds_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DiscoverFeedsInput],
    discovered: dex.StepTarget[QueryResult[DiscoveredFeeds]],
    not_found: dex.StepTarget[QueryResult[DiscoveredFeeds]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DiscoveredFeeds]] | None = None,
    unreachable: dex.StepTarget[QueryResult[DiscoveredFeeds]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DiscoveredFeeds]] | None = None,
    defect: dex.StepTarget[QueryResult[DiscoveredFeeds]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DiscoveredFeeds]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, DiscoverFeedsInput, DiscoveredFeeds]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Web Feeds Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Web Feeds Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Web Feeds Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "discovered": discovered,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if unreachable is not None:
        branches["unreachable"] = unreachable
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "discover_feeds"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_discover_feeds_step, '__module__', 'dex_connectors.superdurable_web_feed.steps')

def new_read_sitemap_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ReadSitemapInput],
    read: dex.StepTarget[QueryResult[Sitemap]],
    not_modified: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    not_found: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    unreachable: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    defect: dex.StepTarget[QueryResult[Sitemap]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Sitemap]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ReadSitemapInput, Sitemap]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Web Feeds Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Web Feeds Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Web Feeds Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "read": read,
    }
    if not_modified is not None:
        branches["notModified"] = not_modified
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if unreachable is not None:
        branches["unreachable"] = unreachable
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "read_sitemap"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_read_sitemap_step, '__module__', 'dex_connectors.superdurable_web_feed.steps')

def new_read_page_metadata_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ReadPageMetadataInput],
    read: dex.StepTarget[QueryResult[PageMetadata]],
    not_found: dex.StepTarget[QueryResult[PageMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PageMetadata]] | None = None,
    unreachable: dex.StepTarget[QueryResult[PageMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PageMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[PageMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PageMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ReadPageMetadataInput, PageMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Web Feeds Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Web Feeds Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Web Feeds Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "read": read,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if unreachable is not None:
        branches["unreachable"] = unreachable
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "read_page_metadata"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_read_page_metadata_step, '__module__', 'dex_connectors.superdurable_web_feed.steps')

def new_read_page_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ReadPageInput],
    read: dex.StepTarget[QueryResult[Page]],
    not_modified: dex.StepTarget[QueryResult[Page]] | None = None,
    not_found: dex.StepTarget[QueryResult[Page]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Page]] | None = None,
    unreachable: dex.StepTarget[QueryResult[Page]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Page]] | None = None,
    defect: dex.StepTarget[QueryResult[Page]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Page]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ReadPageInput, Page]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Web Feeds Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Web Feeds Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Web Feeds Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "read": read,
    }
    if not_modified is not None:
        branches["notModified"] = not_modified
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if unreachable is not None:
        branches["unreachable"] = unreachable
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "read_page"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_read_page_step, '__module__', 'dex_connectors.superdurable_web_feed.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
