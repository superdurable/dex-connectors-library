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
from ..models import Account, AccountDeletion, Accounts, Contact, CreateAccountInput, DeleteAccountInput, FindContactInput, GetAccountInput, ListAccountsInput, UpdateAccountInput

StepInput = TypeVar("StepInput")

def new_find_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], FindContactInput],
    found: dex.StepTarget[QueryResult[Contact]],
    missing: dex.StepTarget[QueryResult[Contact]] | None = None,
    multiple_matches: dex.StepTarget[QueryResult[Contact]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Contact]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Contact]] | None = None,
    defect: dex.StepTarget[QueryResult[Contact]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Contact]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, FindContactInput, Contact]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Dynamics 365 Sales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
    if multiple_matches is not None:
        branches["multipleMatches"] = multiple_matches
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
            operation=_bound_operation(connection, "find_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_find_contact_step, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.steps')

def new_list_accounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAccountsInput],
    listed: dex.StepTarget[QueryResult[Accounts]],
    provider_rejected: dex.StepTarget[QueryResult[Accounts]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Accounts]] | None = None,
    defect: dex.StepTarget[QueryResult[Accounts]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Accounts]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAccountsInput, Accounts]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Dynamics 365 Sales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_accounts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_accounts_step, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.steps')

def new_get_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAccountInput],
    found: dex.StepTarget[QueryResult[Account]],
    missing: dex.StepTarget[QueryResult[Account]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Account]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Account]] | None = None,
    defect: dex.StepTarget[QueryResult[Account]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Account]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAccountInput, Account]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Dynamics 365 Sales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if missing is not None:
        branches["missing"] = missing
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
            operation=_bound_operation(connection, "get_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_account_step, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.steps')

def new_create_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAccountInput],
    created: dex.StepTarget[MutationResult[Account]],
    provider_rejected: dex.StepTarget[MutationResult[Account]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[Account]] | None = None,
    defect: dex.StepTarget[MutationResult[Account]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Account]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAccountInput, Account]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Dynamics 365 Sales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_account_step, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.steps')

def new_update_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAccountInput],
    updated: dex.StepTarget[MutationResult[Account]],
    missing: dex.StepTarget[MutationResult[Account]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[Account]] | None = None,
    defect: dex.StepTarget[MutationResult[Account]] | None = None,
    result_attribute: dex.Attribute[MutationResult[Account]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAccountInput, Account]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Dynamics 365 Sales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if missing is not None:
        branches["missing"] = missing
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_account_step, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.steps')

def new_delete_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteAccountInput],
    deleted: dex.StepTarget[MutationResult[AccountDeletion]],
    provider_rejected: dex.StepTarget[MutationResult[AccountDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[AccountDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AccountDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAccountInput, AccountDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Microsoft Dynamics 365 Sales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Microsoft Dynamics 365 Sales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_account_step, '__module__', 'dex_connectors.microsoft_dynamics_365_sales.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
