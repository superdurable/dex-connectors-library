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
from ..models import ContentfulPageInput, ContentfulReadOutput, GetAssetInput, GetContentTypeInput, GetEntryInput, GetEntryOutput, GetSpaceInput, ListEntriesInput, ListEntriesOutput

StepInput = TypeVar("StepInput")

def new_get_entry_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEntryInput],
    found: dex.StepTarget[QueryResult[GetEntryOutput]],
    not_found: dex.StepTarget[QueryResult[GetEntryOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetEntryOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetEntryOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetEntryOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetEntryOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEntryInput, GetEntryOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_entry"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_entry_step, '__module__', 'dex_connectors.contentful.steps')

def new_list_entries_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEntriesInput],
    listed: dex.StepTarget[QueryResult[ListEntriesOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListEntriesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListEntriesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListEntriesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListEntriesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEntriesInput, ListEntriesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_entries"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_entries_step, '__module__', 'dex_connectors.contentful.steps')

def new_get_asset_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAssetInput],
    found: dex.StepTarget[QueryResult[ContentfulReadOutput]],
    not_found: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContentfulReadOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAssetInput, ContentfulReadOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_asset"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_asset_step, '__module__', 'dex_connectors.contentful.steps')

def new_list_assets_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContentfulPageInput],
    listed: dex.StepTarget[QueryResult[ContentfulReadOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContentfulReadOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ContentfulPageInput, ContentfulReadOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_assets"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_assets_step, '__module__', 'dex_connectors.contentful.steps')

def new_get_content_type_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContentTypeInput],
    found: dex.StepTarget[QueryResult[ContentfulReadOutput]],
    not_found: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContentfulReadOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContentTypeInput, ContentfulReadOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_content_type"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_content_type_step, '__module__', 'dex_connectors.contentful.steps')

def new_list_content_types_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContentfulPageInput],
    listed: dex.StepTarget[QueryResult[ContentfulReadOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContentfulReadOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ContentfulPageInput, ContentfulReadOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_content_types"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_content_types_step, '__module__', 'dex_connectors.contentful.steps')

def new_get_space_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSpaceInput],
    found: dex.StepTarget[QueryResult[ContentfulReadOutput]],
    not_found: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContentfulReadOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSpaceInput, ContentfulReadOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_space"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_space_step, '__module__', 'dex_connectors.contentful.steps')

def new_list_locales_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContentfulPageInput],
    listed: dex.StepTarget[QueryResult[ContentfulReadOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ContentfulReadOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContentfulReadOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ContentfulPageInput, ContentfulReadOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Contentful Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Contentful Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Contentful Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_locales"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_locales_step, '__module__', 'dex_connectors.contentful.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
