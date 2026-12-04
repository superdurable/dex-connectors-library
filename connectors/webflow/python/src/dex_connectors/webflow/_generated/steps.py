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
from ..models import GetCollectionInput, GetCollectionItemInput, GetCollectionItemOutput, GetCollectionOutput, ListCollectionItemsInput, ListCollectionItemsOutput, ListCollectionsInput, ListCollectionsOutput

StepInput = TypeVar("StepInput")

def new_list_collection_items_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCollectionItemsInput],
    listed: dex.StepTarget[QueryResult[ListCollectionItemsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListCollectionItemsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListCollectionItemsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListCollectionItemsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListCollectionItemsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCollectionItemsInput, ListCollectionItemsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Webflow Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Webflow Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Webflow Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_collection_items"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_collection_items_step, '__module__', 'dex_connectors.webflow.steps')

def new_get_collection_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCollectionItemInput],
    found: dex.StepTarget[QueryResult[GetCollectionItemOutput]],
    not_found: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetCollectionItemOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCollectionItemInput, GetCollectionItemOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Webflow Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Webflow Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Webflow Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_collection_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_collection_item_step, '__module__', 'dex_connectors.webflow.steps')

def new_list_collections_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCollectionsInput],
    listed: dex.StepTarget[QueryResult[ListCollectionsOutput]],
    not_found: dex.StepTarget[QueryResult[ListCollectionsOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ListCollectionsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListCollectionsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListCollectionsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListCollectionsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCollectionsInput, ListCollectionsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Webflow Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Webflow Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Webflow Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_collections"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_collections_step, '__module__', 'dex_connectors.webflow.steps')

def new_get_collection_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCollectionInput],
    found: dex.StepTarget[QueryResult[GetCollectionOutput]],
    not_found: dex.StepTarget[QueryResult[GetCollectionOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetCollectionOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetCollectionOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetCollectionOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetCollectionOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCollectionInput, GetCollectionOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Webflow Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Webflow Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Webflow Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_collection"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_collection_step, '__module__', 'dex_connectors.webflow.steps')

def new_list_live_collection_items_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCollectionItemsInput],
    listed: dex.StepTarget[QueryResult[ListCollectionItemsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListCollectionItemsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListCollectionItemsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListCollectionItemsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListCollectionItemsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCollectionItemsInput, ListCollectionItemsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Webflow Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Webflow Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Webflow Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_live_collection_items"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_live_collection_items_step, '__module__', 'dex_connectors.webflow.steps')

def new_get_live_collection_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCollectionItemInput],
    found: dex.StepTarget[QueryResult[GetCollectionItemOutput]],
    not_found: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetCollectionItemOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetCollectionItemOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCollectionItemInput, GetCollectionItemOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Webflow Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Webflow Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Webflow Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_live_collection_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_live_collection_item_step, '__module__', 'dex_connectors.webflow.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
