# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import AccountsSnapshot, GetAccountsInput, GetItemInput, ItemRemoval, ItemSummary, RemoveItemInput

StepInput = TypeVar("StepInput")

def new_get_accounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAccountsInput],
    found: dex.StepTarget[QueryResult[AccountsSnapshot]],
    not_found: dex.StepTarget[QueryResult[AccountsSnapshot]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AccountsSnapshot]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountsSnapshot]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountsSnapshot]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountsSnapshot]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAccountsInput, AccountsSnapshot]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Plaid Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Plaid Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Plaid Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_accounts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_accounts_step, '__module__', 'dex_connectors.plaid.steps')

def new_get_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetItemInput],
    found: dex.StepTarget[QueryResult[ItemSummary]],
    not_found: dex.StepTarget[QueryResult[ItemSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ItemSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ItemSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ItemSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ItemSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetItemInput, ItemSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Plaid Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Plaid Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Plaid Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_item_step, '__module__', 'dex_connectors.plaid.steps')

def new_remove_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RemoveItemInput],
    removed: dex.StepTarget[MutationResult[ItemRemoval]],
    provider_rejected: dex.StepTarget[MutationResult[ItemRemoval]] | None = None,
    defect: dex.StepTarget[MutationResult[ItemRemoval]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ItemRemoval]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> MutationStep[StepInput, RemoveItemInput, ItemRemoval]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Plaid Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Plaid Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Plaid Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "remove_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_item_step, '__module__', 'dex_connectors.plaid.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
