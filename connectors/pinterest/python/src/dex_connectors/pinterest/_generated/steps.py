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
from ..models import Board, BoardSectionsPage, BoardsPage, GetBoardInput, GetPinInput, ListBoardPinsInput, ListBoardSectionPinsInput, ListBoardSectionsInput, ListBoardsInput, ListPinsInput, Pin, PinsPage

StepInput = TypeVar("StepInput")

def new_get_board_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetBoardInput],
    found: dex.StepTarget[QueryResult[Board]],
    not_found: dex.StepTarget[QueryResult[Board]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Board]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Board]] | None = None,
    defect: dex.StepTarget[QueryResult[Board]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Board]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetBoardInput, Board]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinterest Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinterest Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinterest Step annotations must be strings")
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

setattr(new_get_board_step, '__module__', 'dex_connectors.pinterest.steps')

def new_get_pin_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPinInput],
    found: dex.StepTarget[QueryResult[Pin]],
    not_found: dex.StepTarget[QueryResult[Pin]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Pin]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Pin]] | None = None,
    defect: dex.StepTarget[QueryResult[Pin]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Pin]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPinInput, Pin]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinterest Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinterest Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinterest Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_pin"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_pin_step, '__module__', 'dex_connectors.pinterest.steps')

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
        raise ValueError("Pinterest Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinterest Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinterest Step annotations must be strings")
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

setattr(new_list_boards_step, '__module__', 'dex_connectors.pinterest.steps')

def new_list_board_pins_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBoardPinsInput],
    listed: dex.StepTarget[QueryResult[PinsPage]],
    provider_rejected: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PinsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBoardPinsInput, PinsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinterest Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinterest Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinterest Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_board_pins"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_board_pins_step, '__module__', 'dex_connectors.pinterest.steps')

def new_list_board_sections_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBoardSectionsInput],
    listed: dex.StepTarget[QueryResult[BoardSectionsPage]],
    provider_rejected: dex.StepTarget[QueryResult[BoardSectionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[BoardSectionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[BoardSectionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[BoardSectionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBoardSectionsInput, BoardSectionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinterest Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinterest Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinterest Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_board_sections"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_board_sections_step, '__module__', 'dex_connectors.pinterest.steps')

def new_list_board_section_pins_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListBoardSectionPinsInput],
    listed: dex.StepTarget[QueryResult[PinsPage]],
    provider_rejected: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PinsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListBoardSectionPinsInput, PinsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinterest Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinterest Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinterest Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_board_section_pins"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_board_section_pins_step, '__module__', 'dex_connectors.pinterest.steps')

def new_list_pins_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPinsInput],
    listed: dex.StepTarget[QueryResult[PinsPage]],
    provider_rejected: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PinsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PinsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPinsInput, PinsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Pinterest Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Pinterest Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Pinterest Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_pins"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_pins_step, '__module__', 'dex_connectors.pinterest.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
