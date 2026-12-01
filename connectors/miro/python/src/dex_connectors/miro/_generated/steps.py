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
from ..models import BoardItemMetadata, BoardItemsPage, BoardMembersPage, BoardMetadata, BoardsPage, GetBoardInput, GetBoardItemInput, ListBoardItemsInput, ListBoardMembersInput, ListBoardsInput

StepInput = TypeVar("StepInput")

def new_list_boards_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBoardsInput],
    listed: dex.StepTarget[QueryResult[BoardsPage]],
    provider_rejected: dex.StepTarget[QueryResult[BoardsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoardsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BoardsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoardsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBoardsInput, BoardsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Miro Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Miro Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Miro Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_boards"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_boards_step, '__module__', 'dex_connectors.miro.steps')

def new_list_board_items_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBoardItemsInput],
    listed: dex.StepTarget[QueryResult[BoardItemsPage]],
    not_found: dex.StepTarget[QueryResult[BoardItemsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BoardItemsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoardItemsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BoardItemsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoardItemsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBoardItemsInput, BoardItemsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Miro Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Miro Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Miro Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_board_items"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_board_items_step, '__module__', 'dex_connectors.miro.steps')

def new_get_board_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetBoardItemInput],
    found: dex.StepTarget[QueryResult[BoardItemMetadata]],
    not_found: dex.StepTarget[QueryResult[BoardItemMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BoardItemMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoardItemMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[BoardItemMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoardItemMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetBoardItemInput, BoardItemMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Miro Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Miro Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Miro Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_board_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_board_item_step, '__module__', 'dex_connectors.miro.steps')

def new_list_board_members_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBoardMembersInput],
    listed: dex.StepTarget[QueryResult[BoardMembersPage]],
    not_found: dex.StepTarget[QueryResult[BoardMembersPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BoardMembersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoardMembersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BoardMembersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoardMembersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBoardMembersInput, BoardMembersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Miro Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Miro Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Miro Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_board_members"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_board_members_step, '__module__', 'dex_connectors.miro.steps')

def new_get_board_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetBoardInput],
    found: dex.StepTarget[QueryResult[BoardMetadata]],
    not_found: dex.StepTarget[QueryResult[BoardMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[BoardMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoardMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[BoardMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoardMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetBoardInput, BoardMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Miro Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Miro Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Miro Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_board"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_board_step, '__module__', 'dex_connectors.miro.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
