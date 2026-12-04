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
from ..models import CompaniesPage, CompanyDeletion, CompanyIDInput, CompanyNameInput, CompanyProfile, ContactDeletion, ContactNote, ContactNoteDeletion, ContactNoteIDInput, ContactNotesPage, ContactProfile, ContactTagChange, ContactTagInput, ContactTagsPage, ContactsPage, CreateContactNoteInput, CreateEmailRecordInput, CreateOrderInput, CreateProductInput, EmailRecord, EmailRecordDeletion, EmailRecordIDInput, EmailSendReceipt, EmailsPage, FileDeletion, FileIDInput, FilesPage, GetContactInput, ListCompaniesInput, ListContactNotesInput, ListContactTagsInput, ListContactsInput, ListEmailsInput, ListFilesInput, ListOrdersInput, ListProductsInput, OrderDeletion, OrderIDInput, OrderProfile, OrdersPage, ProductDeletion, ProductIDInput, ProductProfile, ProductsPage, SendEmailInput, UpdateCompanyInput, UpdateContactNoteInput, UpdateOrderTitleInput, UpdateProductInput, UpsertContactInput

StepInput = TypeVar("StepInput")

def new_get_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactInput],
    found: dex.StepTarget[QueryResult[ContactProfile]],
    not_found: dex.StepTarget[QueryResult[ContactProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetContactInput, ContactProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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

setattr(new_get_contact_step, '__module__', 'dex_connectors.keap.steps')

def new_list_contacts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactsInput],
    listed: dex.StepTarget[QueryResult[ContactsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactsInput, ContactsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contacts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contacts_step, '__module__', 'dex_connectors.keap.steps')

def new_upsert_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertContactInput],
    upserted: dex.StepTarget[MutationResult[ContactProfile]],
    provider_rejected: dex.StepTarget[MutationResult[ContactProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertContactInput, ContactProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "upserted": upserted,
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
            operation=_bound_operation(connection, "upsert_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_contact_step, '__module__', 'dex_connectors.keap.steps')

def new_delete_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetContactInput],
    deleted: dex.StepTarget[MutationResult[ContactDeletion]],
    not_found: dex.StepTarget[MutationResult[ContactDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetContactInput, ContactDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_contact_step, '__module__', 'dex_connectors.keap.steps')

def new_get_company_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CompanyIDInput],
    found: dex.StepTarget[QueryResult[CompanyProfile]],
    not_found: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[CompanyProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CompanyProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, CompanyIDInput, CompanyProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_company"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_company_step, '__module__', 'dex_connectors.keap.steps')

def new_list_companies_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCompaniesInput],
    listed: dex.StepTarget[QueryResult[CompaniesPage]],
    provider_rejected: dex.StepTarget[QueryResult[CompaniesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CompaniesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CompaniesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CompaniesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCompaniesInput, CompaniesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_companies"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_companies_step, '__module__', 'dex_connectors.keap.steps')

def new_create_company_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CompanyNameInput],
    created: dex.StepTarget[MutationResult[CompanyProfile]],
    provider_rejected: dex.StepTarget[MutationResult[CompanyProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CompanyProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[CompanyProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CompanyProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CompanyNameInput, CompanyProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_company"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_company_step, '__module__', 'dex_connectors.keap.steps')

def new_update_company_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCompanyInput],
    updated: dex.StepTarget[MutationResult[CompanyProfile]],
    not_found: dex.StepTarget[MutationResult[CompanyProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CompanyProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CompanyProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[CompanyProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CompanyProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCompanyInput, CompanyProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_company"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_company_step, '__module__', 'dex_connectors.keap.steps')

def new_delete_company_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CompanyIDInput],
    deleted: dex.StepTarget[MutationResult[CompanyDeletion]],
    not_found: dex.StepTarget[MutationResult[CompanyDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CompanyDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CompanyDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[CompanyDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CompanyDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CompanyIDInput, CompanyDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_company"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_company_step, '__module__', 'dex_connectors.keap.steps')

def new_get_contact_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContactNoteIDInput],
    found: dex.StepTarget[QueryResult[ContactNote]],
    not_found: dex.StepTarget[QueryResult[ContactNote]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactNote]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactNote]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactNote]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactNote]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ContactNoteIDInput, ContactNote]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_contact_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_contact_note_step, '__module__', 'dex_connectors.keap.steps')

def new_list_contact_notes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactNotesInput],
    listed: dex.StepTarget[QueryResult[ContactNotesPage]],
    not_found: dex.StepTarget[QueryResult[ContactNotesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactNotesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactNotesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactNotesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactNotesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactNotesInput, ContactNotesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contact_notes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_notes_step, '__module__', 'dex_connectors.keap.steps')

def new_create_contact_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateContactNoteInput],
    created: dex.StepTarget[MutationResult[ContactNote]],
    provider_rejected: dex.StepTarget[MutationResult[ContactNote]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ContactNote]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactNote]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactNote]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateContactNoteInput, ContactNote]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_contact_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_contact_note_step, '__module__', 'dex_connectors.keap.steps')

def new_update_contact_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateContactNoteInput],
    updated: dex.StepTarget[MutationResult[ContactNote]],
    not_found: dex.StepTarget[MutationResult[ContactNote]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactNote]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactNote]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactNote]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactNote]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateContactNoteInput, ContactNote]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_contact_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_contact_note_step, '__module__', 'dex_connectors.keap.steps')

def new_delete_contact_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContactNoteIDInput],
    deleted: dex.StepTarget[MutationResult[ContactNoteDeletion]],
    not_found: dex.StepTarget[MutationResult[ContactNoteDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactNoteDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactNoteDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactNoteDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactNoteDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ContactNoteIDInput, ContactNoteDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_contact_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_contact_note_step, '__module__', 'dex_connectors.keap.steps')

def new_list_contact_tags_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactTagsInput],
    listed: dex.StepTarget[QueryResult[ContactTagsPage]],
    not_found: dex.StepTarget[QueryResult[ContactTagsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactTagsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactTagsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactTagsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactTagsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactTagsInput, ContactTagsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contact_tags"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_tags_step, '__module__', 'dex_connectors.keap.steps')

def new_apply_contact_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContactTagInput],
    applied: dex.StepTarget[MutationResult[ContactTagChange]],
    not_found: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactTagChange]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ContactTagInput, ContactTagChange]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "applied": applied,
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
            operation=_bound_operation(connection, "apply_contact_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_apply_contact_tag_step, '__module__', 'dex_connectors.keap.steps')

def new_remove_contact_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ContactTagInput],
    removed: dex.StepTarget[MutationResult[ContactTagChange]],
    not_found: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactTagChange]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactTagChange]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ContactTagInput, ContactTagChange]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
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
            operation=_bound_operation(connection, "remove_contact_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_contact_tag_step, '__module__', 'dex_connectors.keap.steps')

def new_get_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], OrderIDInput],
    found: dex.StepTarget[QueryResult[OrderProfile]],
    not_found: dex.StepTarget[QueryResult[OrderProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[OrderProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[OrderProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[OrderProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[OrderProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, OrderIDInput, OrderProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_order_step, '__module__', 'dex_connectors.keap.steps')

def new_list_orders_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListOrdersInput],
    listed: dex.StepTarget[QueryResult[OrdersPage]],
    provider_rejected: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[OrdersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[OrdersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListOrdersInput, OrdersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_orders"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_orders_step, '__module__', 'dex_connectors.keap.steps')

def new_create_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateOrderInput],
    created: dex.StepTarget[MutationResult[OrderProfile]],
    provider_rejected: dex.StepTarget[MutationResult[OrderProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[OrderProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[OrderProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[OrderProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateOrderInput, OrderProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_order_step, '__module__', 'dex_connectors.keap.steps')

def new_update_order_title_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateOrderTitleInput],
    updated: dex.StepTarget[MutationResult[OrderProfile]],
    not_found: dex.StepTarget[MutationResult[OrderProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[OrderProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[OrderProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[OrderProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[OrderProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateOrderTitleInput, OrderProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_order_title"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_order_title_step, '__module__', 'dex_connectors.keap.steps')

def new_delete_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], OrderIDInput],
    deleted: dex.StepTarget[MutationResult[OrderDeletion]],
    not_found: dex.StepTarget[MutationResult[OrderDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[OrderDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[OrderDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[OrderDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[OrderDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, OrderIDInput, OrderDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_order_step, '__module__', 'dex_connectors.keap.steps')

def new_get_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ProductIDInput],
    found: dex.StepTarget[QueryResult[ProductProfile]],
    not_found: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProductProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ProductIDInput, ProductProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_product_step, '__module__', 'dex_connectors.keap.steps')

def new_list_products_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListProductsInput],
    listed: dex.StepTarget[QueryResult[ProductsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ProductsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProductsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ProductsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProductsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListProductsInput, ProductsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_products"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_products_step, '__module__', 'dex_connectors.keap.steps')

def new_create_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateProductInput],
    created: dex.StepTarget[MutationResult[ProductProfile]],
    provider_rejected: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProductProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateProductInput, ProductProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_product_step, '__module__', 'dex_connectors.keap.steps')

def new_update_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateProductInput],
    updated: dex.StepTarget[MutationResult[ProductProfile]],
    not_found: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProductProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateProductInput, ProductProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_product_step, '__module__', 'dex_connectors.keap.steps')

def new_delete_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ProductIDInput],
    deleted: dex.StepTarget[MutationResult[ProductDeletion]],
    not_found: dex.StepTarget[MutationResult[ProductDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ProductDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ProductDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[ProductDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProductDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ProductIDInput, ProductDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_product_step, '__module__', 'dex_connectors.keap.steps')

def new_list_emails_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEmailsInput],
    listed: dex.StepTarget[QueryResult[EmailsPage]],
    provider_rejected: dex.StepTarget[QueryResult[EmailsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EmailsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EmailsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EmailsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEmailsInput, EmailsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_emails"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_emails_step, '__module__', 'dex_connectors.keap.steps')

def new_create_email_record_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateEmailRecordInput],
    created: dex.StepTarget[MutationResult[EmailRecord]],
    provider_rejected: dex.StepTarget[MutationResult[EmailRecord]] | None = None,
    uncertain: dex.StepTarget[MutationResult[EmailRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[EmailRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EmailRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateEmailRecordInput, EmailRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_email_record"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_email_record_step, '__module__', 'dex_connectors.keap.steps')

def new_send_email_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendEmailInput],
    sent: dex.StepTarget[MutationResult[EmailSendReceipt]],
    provider_rejected: dex.StepTarget[MutationResult[EmailSendReceipt]] | None = None,
    uncertain: dex.StepTarget[MutationResult[EmailSendReceipt]] | None = None,
    defect: dex.StepTarget[MutationResult[EmailSendReceipt]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EmailSendReceipt]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendEmailInput, EmailSendReceipt]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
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
            operation=_bound_operation(connection, "send_email"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_email_step, '__module__', 'dex_connectors.keap.steps')

def new_delete_email_record_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], EmailRecordIDInput],
    deleted: dex.StepTarget[MutationResult[EmailRecordDeletion]],
    not_found: dex.StepTarget[MutationResult[EmailRecordDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EmailRecordDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EmailRecordDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[EmailRecordDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EmailRecordDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, EmailRecordIDInput, EmailRecordDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_email_record"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_email_record_step, '__module__', 'dex_connectors.keap.steps')

def new_list_files_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListFilesInput],
    listed: dex.StepTarget[QueryResult[FilesPage]],
    provider_rejected: dex.StepTarget[QueryResult[FilesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FilesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[FilesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FilesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListFilesInput, FilesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_files"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_files_step, '__module__', 'dex_connectors.keap.steps')

def new_delete_file_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], FileIDInput],
    deleted: dex.StepTarget[MutationResult[FileDeletion]],
    not_found: dex.StepTarget[MutationResult[FileDeletion]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[FileDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[FileDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[FileDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FileDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, FileIDInput, FileDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Keap Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Keap Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Keap Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_file"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_file_step, '__module__', 'dex_connectors.keap.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
