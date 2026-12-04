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
from ..models import AppointmentMetadata, AppointmentPage, CRMRecordMetadata, CRMRecordsPage, CRMViews, ContactMetadata, ContactViews, ContactsPage, CreateAccountInput, CreateAppointmentInput, CreateContactInput, CreateDealInput, CreateNoteInput, CreateSalesActivityInput, DeleteAccountInput, DeleteAppointmentInput, DeleteContactInput, DeleteDealInput, DeleteNoteInput, DeleteSalesActivityInput, DeletedCRMRecord, DeletedContact, GetAccountInput, GetAppointmentInput, GetContactInput, GetDealInput, GetSalesActivityInput, ListAccountViewsInput, ListAccountsInput, ListAppointmentsInput, ListContactViewsInput, ListContactsInput, ListDealViewsInput, ListDealsInput, ListSalesActivitiesInput, NoteMetadata, SalesActivityMetadata, SalesActivityPage, UpdateAccountInput, UpdateAppointmentInput, UpdateContactInput, UpdateDealInput, UpdateNoteInput, UpdateSalesActivityInput

StepInput = TypeVar("StepInput")

def new_list_contact_views_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactViewsInput],
    listed: dex.StepTarget[QueryResult[ContactViews]],
    provider_rejected: dex.StepTarget[QueryResult[ContactViews]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactViews]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactViews]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactViews]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactViewsInput, ContactViews]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contact_views"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_views_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_get_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactInput],
    found: dex.StepTarget[QueryResult[ContactMetadata]],
    not_found: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactInput, ContactMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_list_contacts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactsInput],
    listed: dex.StepTarget[QueryResult[ContactsPage]],
    not_found: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactsInput, ContactsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contacts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contacts_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_create_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateContactInput],
    created: dex.StepTarget[MutationResult[ContactMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateContactInput, ContactMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_contact_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_update_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateContactInput],
    updated: dex.StepTarget[MutationResult[ContactMetadata]],
    not_found: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateContactInput, ContactMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "update_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_contact_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_delete_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteContactInput],
    deleted: dex.StepTarget[MutationResult[DeletedContact]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedContact]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedContact]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedContact]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteContactInput, DeletedContact]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_contact_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_list_account_views_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAccountViewsInput],
    listed: dex.StepTarget[QueryResult[CRMViews]],
    provider_rejected: dex.StepTarget[QueryResult[CRMViews]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CRMViews]] | None = None,
    defect: dex.StepTarget[QueryResult[CRMViews]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CRMViews]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAccountViewsInput, CRMViews]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_account_views"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_account_views_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_get_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAccountInput],
    found: dex.StepTarget[QueryResult[CRMRecordMetadata]],
    not_found: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CRMRecordMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAccountInput, CRMRecordMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_account_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_list_accounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAccountsInput],
    listed: dex.StepTarget[QueryResult[CRMRecordsPage]],
    not_found: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CRMRecordsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAccountsInput, CRMRecordsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_accounts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_accounts_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_create_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAccountInput],
    created: dex.StepTarget[MutationResult[CRMRecordMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CRMRecordMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAccountInput, CRMRecordMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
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
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_account_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_update_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAccountInput],
    updated: dex.StepTarget[MutationResult[CRMRecordMetadata]],
    not_found: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CRMRecordMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAccountInput, CRMRecordMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "update_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_account_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_delete_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteAccountInput],
    deleted: dex.StepTarget[MutationResult[DeletedCRMRecord]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedCRMRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAccountInput, DeletedCRMRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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

setattr(new_delete_account_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_list_deal_views_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDealViewsInput],
    listed: dex.StepTarget[QueryResult[CRMViews]],
    provider_rejected: dex.StepTarget[QueryResult[CRMViews]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CRMViews]] | None = None,
    defect: dex.StepTarget[QueryResult[CRMViews]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CRMViews]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDealViewsInput, CRMViews]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_deal_views"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_deal_views_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_get_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDealInput],
    found: dex.StepTarget[QueryResult[CRMRecordMetadata]],
    not_found: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[CRMRecordMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CRMRecordMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDealInput, CRMRecordMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_deal"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_deal_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_list_deals_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDealsInput],
    listed: dex.StepTarget[QueryResult[CRMRecordsPage]],
    not_found: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CRMRecordsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CRMRecordsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDealsInput, CRMRecordsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_deals"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_deals_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_create_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDealInput],
    created: dex.StepTarget[MutationResult[CRMRecordMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CRMRecordMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDealInput, CRMRecordMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_deal"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_deal_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_update_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateDealInput],
    updated: dex.StepTarget[MutationResult[CRMRecordMetadata]],
    not_found: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[CRMRecordMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CRMRecordMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateDealInput, CRMRecordMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
    }
    if not_found is not None:
        branches["notFound"] = not_found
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
            operation=_bound_operation(connection, "update_deal"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_deal_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_delete_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteDealInput],
    deleted: dex.StepTarget[MutationResult[DeletedCRMRecord]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedCRMRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteDealInput, DeletedCRMRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_deal"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_deal_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_create_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateNoteInput],
    created: dex.StepTarget[MutationResult[NoteMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[NoteMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateNoteInput, NoteMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_note_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_update_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateNoteInput],
    updated: dex.StepTarget[MutationResult[NoteMetadata]],
    not_found: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[NoteMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[NoteMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateNoteInput, NoteMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_note_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_delete_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteNoteInput],
    deleted: dex.StepTarget[MutationResult[DeletedCRMRecord]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedCRMRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteNoteInput, DeletedCRMRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_note_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_get_appointment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAppointmentInput],
    found: dex.StepTarget[QueryResult[AppointmentMetadata]],
    not_found: dex.StepTarget[QueryResult[AppointmentMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AppointmentMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AppointmentMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[AppointmentMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AppointmentMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAppointmentInput, AppointmentMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_appointment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_appointment_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_list_appointments_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAppointmentsInput],
    listed: dex.StepTarget[QueryResult[AppointmentPage]],
    provider_rejected: dex.StepTarget[QueryResult[AppointmentPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AppointmentPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AppointmentPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AppointmentPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAppointmentsInput, AppointmentPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_appointments"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_appointments_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_create_appointment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAppointmentInput],
    created: dex.StepTarget[MutationResult[AppointmentMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[AppointmentMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[AppointmentMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[AppointmentMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AppointmentMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAppointmentInput, AppointmentMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_appointment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_appointment_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_update_appointment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAppointmentInput],
    updated: dex.StepTarget[MutationResult[AppointmentMetadata]],
    not_found: dex.StepTarget[MutationResult[AppointmentMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AppointmentMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[AppointmentMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AppointmentMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAppointmentInput, AppointmentMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_appointment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_appointment_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_delete_appointment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteAppointmentInput],
    deleted: dex.StepTarget[MutationResult[DeletedCRMRecord]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedCRMRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAppointmentInput, DeletedCRMRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_appointment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_appointment_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_get_sales_activity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSalesActivityInput],
    found: dex.StepTarget[QueryResult[SalesActivityMetadata]],
    not_found: dex.StepTarget[QueryResult[SalesActivityMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SalesActivityMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SalesActivityMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[SalesActivityMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SalesActivityMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSalesActivityInput, SalesActivityMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_sales_activity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_sales_activity_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_list_sales_activities_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSalesActivitiesInput],
    listed: dex.StepTarget[QueryResult[SalesActivityPage]],
    provider_rejected: dex.StepTarget[QueryResult[SalesActivityPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SalesActivityPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SalesActivityPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SalesActivityPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSalesActivitiesInput, SalesActivityPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_sales_activities"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sales_activities_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_create_sales_activity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSalesActivityInput],
    created: dex.StepTarget[MutationResult[SalesActivityMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[SalesActivityMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SalesActivityMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SalesActivityMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SalesActivityMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSalesActivityInput, SalesActivityMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_sales_activity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_sales_activity_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_update_sales_activity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSalesActivityInput],
    updated: dex.StepTarget[MutationResult[SalesActivityMetadata]],
    not_found: dex.StepTarget[MutationResult[SalesActivityMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SalesActivityMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[SalesActivityMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SalesActivityMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSalesActivityInput, SalesActivityMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_sales_activity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_sales_activity_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')

def new_delete_sales_activity_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSalesActivityInput],
    deleted: dex.StepTarget[MutationResult[DeletedCRMRecord]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedCRMRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedCRMRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSalesActivityInput, DeletedCRMRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Freshsales Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Freshsales Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Freshsales Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_sales_activity"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_sales_activity_step, '__module__', 'dex_connectors.freshworks_freshsales.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
