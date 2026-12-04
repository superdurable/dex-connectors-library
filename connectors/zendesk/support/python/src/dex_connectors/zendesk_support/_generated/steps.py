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
from ..models import CountOrganizationsInput, CountOrganizationsOutput, CreateOrganizationInput, CreateOrganizationOutput, CreateTicketInput, CreateTicketOutput, CreateUserInput, CreateUserOutput, DeleteOrganizationInput, DeleteOrganizationOutput, DeleteTicketInput, DeleteTicketOutput, DeleteUserInput, DeleteUserOutput, GetOrganizationInput, GetOrganizationOutput, GetOrganizationRelatedInput, GetOrganizationRelatedOutput, GetTicketFieldInput, GetTicketFieldOutput, GetTicketInput, GetUserInput, GetUserOutput, GetUserRelatedInput, GetUserRelatedOutput, ListOrganizationsInput, ListOrganizationsOutput, ListTicketFieldsInput, ListTicketFieldsOutput, ListTicketsInput, ListTicketsOutput, ListUserOrganizationsInput, ListUserOrganizationsOutput, ListUsersInput, ListUsersOutput, RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput, SearchTicketsInput, SearchTicketsOutput, SearchUsersInput, SearchUsersOutput, TicketDetails, UpdateOrganizationInput, UpdateOrganizationOutput, UpdateTicketInput, UpdateTicketOutput, UpdateUserInput, UpdateUserOutput

StepInput = TypeVar("StepInput")

def new_list_tickets_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTicketsInput],
    listed: dex.StepTarget[QueryResult[ListTicketsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListTicketsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListTicketsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListTicketsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListTicketsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTicketsInput, ListTicketsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_tickets"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_tickets_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_delete_ticket_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteTicketInput],
    deleted: dex.StepTarget[MutationResult[DeleteTicketOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteTicketOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteTicketOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteTicketOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteTicketOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteTicketInput, DeleteTicketOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_ticket"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_ticket_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_recover_suspended_ticket_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RecoverSuspendedTicketInput],
    recovered: dex.StepTarget[MutationResult[RecoverSuspendedTicketOutput]],
    not_found: dex.StepTarget[MutationResult[RecoverSuspendedTicketOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RecoverSuspendedTicketOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[RecoverSuspendedTicketOutput]] | None = None,
    uncertain: dex.StepTarget[MutationResult[RecoverSuspendedTicketOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RecoverSuspendedTicketOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "recovered": recovered,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "recover_suspended_ticket"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_recover_suspended_ticket_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_list_ticket_fields_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTicketFieldsInput],
    listed: dex.StepTarget[QueryResult[ListTicketFieldsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListTicketFieldsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListTicketFieldsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListTicketFieldsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListTicketFieldsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTicketFieldsInput, ListTicketFieldsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ticket_fields"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ticket_fields_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_get_ticket_field_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTicketFieldInput],
    found: dex.StepTarget[QueryResult[GetTicketFieldOutput]],
    not_found: dex.StepTarget[QueryResult[GetTicketFieldOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetTicketFieldOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetTicketFieldOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetTicketFieldOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetTicketFieldOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTicketFieldInput, GetTicketFieldOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ticket_field"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ticket_field_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_list_users_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListUsersInput],
    listed: dex.StepTarget[QueryResult[ListUsersOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListUsersOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListUsersOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListUsersOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListUsersOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListUsersInput, ListUsersOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_users"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_users_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_get_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserInput],
    found: dex.StepTarget[QueryResult[GetUserOutput]],
    not_found: dex.StepTarget[QueryResult[GetUserOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetUserOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetUserOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetUserOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetUserOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserInput, GetUserOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_search_users_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchUsersInput],
    searched: dex.StepTarget[QueryResult[SearchUsersOutput]],
    provider_rejected: dex.StepTarget[QueryResult[SearchUsersOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SearchUsersOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[SearchUsersOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SearchUsersOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchUsersInput, SearchUsersOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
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
            operation=_bound_operation(connection, "search_users"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_users_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_create_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateUserInput],
    created: dex.StepTarget[MutationResult[CreateUserOutput]],
    provider_rejected: dex.StepTarget[MutationResult[CreateUserOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[CreateUserOutput]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreateUserOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreateUserOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateUserInput, CreateUserOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_user_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_update_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateUserInput],
    updated: dex.StepTarget[MutationResult[UpdateUserOutput]],
    not_found: dex.StepTarget[MutationResult[UpdateUserOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdateUserOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdateUserOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdateUserOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateUserInput, UpdateUserOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_user_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_delete_user_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteUserInput],
    deleted: dex.StepTarget[MutationResult[DeleteUserOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteUserOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteUserOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteUserOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteUserOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteUserInput, DeleteUserOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_user"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_user_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_list_organizations_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListOrganizationsInput],
    listed: dex.StepTarget[QueryResult[ListOrganizationsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[ListOrganizationsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListOrganizationsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListOrganizationsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListOrganizationsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListOrganizationsInput, ListOrganizationsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_organizations"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_organizations_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_count_organizations_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CountOrganizationsInput],
    counted: dex.StepTarget[QueryResult[CountOrganizationsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[CountOrganizationsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CountOrganizationsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[CountOrganizationsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CountOrganizationsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, CountOrganizationsInput, CountOrganizationsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "counted": counted,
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
            operation=_bound_operation(connection, "count_organizations"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_count_organizations_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_get_organization_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetOrganizationInput],
    found: dex.StepTarget[QueryResult[GetOrganizationOutput]],
    not_found: dex.StepTarget[QueryResult[GetOrganizationOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetOrganizationOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetOrganizationOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetOrganizationOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetOrganizationOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetOrganizationInput, GetOrganizationOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_organization"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_organization_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_get_organization_related_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetOrganizationRelatedInput],
    found: dex.StepTarget[QueryResult[GetOrganizationRelatedOutput]],
    not_found: dex.StepTarget[QueryResult[GetOrganizationRelatedOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetOrganizationRelatedOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetOrganizationRelatedOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetOrganizationRelatedOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetOrganizationRelatedOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetOrganizationRelatedInput, GetOrganizationRelatedOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_organization_related"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_organization_related_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_list_user_organizations_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListUserOrganizationsInput],
    listed: dex.StepTarget[QueryResult[ListUserOrganizationsOutput]],
    not_found: dex.StepTarget[QueryResult[ListUserOrganizationsOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ListUserOrganizationsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListUserOrganizationsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[ListUserOrganizationsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListUserOrganizationsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListUserOrganizationsInput, ListUserOrganizationsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_user_organizations"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_user_organizations_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_get_user_related_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetUserRelatedInput],
    found: dex.StepTarget[QueryResult[GetUserRelatedOutput]],
    not_found: dex.StepTarget[QueryResult[GetUserRelatedOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetUserRelatedOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetUserRelatedOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetUserRelatedOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetUserRelatedOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetUserRelatedInput, GetUserRelatedOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_user_related"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_user_related_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_create_organization_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateOrganizationInput],
    created: dex.StepTarget[MutationResult[CreateOrganizationOutput]],
    provider_rejected: dex.StepTarget[MutationResult[CreateOrganizationOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[CreateOrganizationOutput]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreateOrganizationOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreateOrganizationOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateOrganizationInput, CreateOrganizationOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_organization"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_organization_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_update_organization_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateOrganizationInput],
    updated: dex.StepTarget[MutationResult[UpdateOrganizationOutput]],
    not_found: dex.StepTarget[MutationResult[UpdateOrganizationOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdateOrganizationOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdateOrganizationOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdateOrganizationOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateOrganizationInput, UpdateOrganizationOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_organization"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_organization_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_delete_organization_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteOrganizationInput],
    deleted: dex.StepTarget[MutationResult[DeleteOrganizationOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteOrganizationOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteOrganizationOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteOrganizationOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteOrganizationOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteOrganizationInput, DeleteOrganizationOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_organization"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_organization_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_search_tickets_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchTicketsInput],
    searched: dex.StepTarget[QueryResult[SearchTicketsOutput]],
    provider_rejected: dex.StepTarget[QueryResult[SearchTicketsOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SearchTicketsOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[SearchTicketsOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SearchTicketsOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchTicketsInput, SearchTicketsOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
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
            operation=_bound_operation(connection, "search_tickets"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_tickets_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_get_ticket_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTicketInput],
    found: dex.StepTarget[QueryResult[TicketDetails]],
    not_found: dex.StepTarget[QueryResult[TicketDetails]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TicketDetails]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TicketDetails]] | None = None,
    defect: dex.StepTarget[QueryResult[TicketDetails]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TicketDetails]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTicketInput, TicketDetails]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ticket"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ticket_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_create_ticket_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTicketInput],
    created: dex.StepTarget[MutationResult[CreateTicketOutput]],
    provider_rejected: dex.StepTarget[MutationResult[CreateTicketOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CreateTicketOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[CreateTicketOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreateTicketOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTicketInput, CreateTicketOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_ticket"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_ticket_step, '__module__', 'dex_connectors.zendesk_support.steps')

def new_update_ticket_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTicketInput],
    updated: dex.StepTarget[MutationResult[UpdateTicketOutput]],
    not_found: dex.StepTarget[MutationResult[UpdateTicketOutput]] | None = None,
    conflict: dex.StepTarget[MutationResult[UpdateTicketOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpdateTicketOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpdateTicketOutput]] | None = None,
    uncertain: dex.StepTarget[MutationResult[UpdateTicketOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[UpdateTicketOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpdateTicketOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTicketInput, UpdateTicketOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Support Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Support Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Support Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if conflict is not None:
        branches["conflict"] = conflict
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_ticket"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_update_ticket_step, '__module__', 'dex_connectors.zendesk_support.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
