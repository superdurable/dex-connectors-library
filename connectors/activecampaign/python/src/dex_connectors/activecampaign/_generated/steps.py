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
from ..models import AccountContactAssociation, AccountContactDeletion, AccountContactsPage, AccountDeletion, AccountMetadata, AccountsPage, ApplyTagToContactInput, ConnectionDeletion, ConnectionMetadata, ConnectionsPage, ContactListMembership, ContactListMembershipsPage, ContactMetadata, ContactTagAssociation, ContactTagAssociations, ContactTagRemoval, ContactsPage, CreateAccountContactInput, CreateAccountInput, CreateConnectionInput, CreateDealInput, CreateDealNoteInput, CreateEcommerceCustomerInput, CreateTagInput, DealDeletion, DealMetadata, DealNoteMetadata, DealNotesPage, DealsPage, DeleteAccountContactInput, DeleteAccountInput, DeleteConnectionInput, DeleteDealInput, DeleteEcommerceCustomerInput, DeleteTagInput, EcommerceCustomerDeletion, EcommerceCustomerMetadata, EcommerceCustomersPage, EcommerceOrderMetadata, EcommerceOrderProductMetadata, EcommerceOrderProductsPage, EcommerceOrderUpsertMetadata, EcommerceOrdersPage, GetAccountContactInput, GetAccountInput, GetConnectionInput, GetContactInput, GetDealInput, GetDealNoteInput, GetEcommerceCustomerInput, GetEcommerceOrderInput, GetEcommerceOrderProductInput, GetListInput, GetTagInput, ListAccountContactsInput, ListAccountsInput, ListConnectionsInput, ListContactListMembershipsInput, ListContactTagsInput, ListContactsInput, ListDealNotesInput, ListDealsInput, ListEcommerceCustomersInput, ListEcommerceOrderProductsInput, ListEcommerceOrdersInput, ListListsInput, ListMetadata, ListProductsForEcommerceOrderInput, ListTagsInput, ListsPage, RemoveTagFromContactInput, SetContactListMembershipInput, SyncContactInput, TagDeletion, TagMetadata, TagsPage, UpdateAccountContactInput, UpdateAccountInput, UpdateConnectionInput, UpdateContactInput, UpdateDealInput, UpdateDealNoteInput, UpdateEcommerceCustomerInput, UpdateTagInput, UpsertEcommerceOrderInput

StepInput = TypeVar("StepInput")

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
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_list_contacts_step, '__module__', 'dex_connectors.activecampaign.steps')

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
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_get_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_accounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAccountsInput],
    listed: dex.StepTarget[QueryResult[AccountsPage]],
    provider_rejected: dex.StepTarget[QueryResult[AccountsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAccountsInput, AccountsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_list_accounts_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAccountInput],
    found: dex.StepTarget[QueryResult[AccountMetadata]],
    not_found: dex.StepTarget[QueryResult[AccountMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AccountMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAccountInput, AccountMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_get_account_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_tags_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTagsInput],
    listed: dex.StepTarget[QueryResult[TagsPage]],
    provider_rejected: dex.StepTarget[QueryResult[TagsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TagsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTagsInput, TagsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_tags"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_tags_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTagInput],
    found: dex.StepTarget[QueryResult[TagMetadata]],
    not_found: dex.StepTarget[QueryResult[TagMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TagMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TagMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[TagMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TagMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTagInput, TagMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_tag_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_lists_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListListsInput],
    listed: dex.StepTarget[QueryResult[ListsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ListsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ListsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListListsInput, ListsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_lists"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_lists_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetListInput],
    found: dex.StepTarget[QueryResult[ListMetadata]],
    not_found: dex.StepTarget[QueryResult[ListMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ListMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ListMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[ListMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ListMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetListInput, ListMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_list_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_deal_notes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDealNotesInput],
    listed: dex.StepTarget[QueryResult[DealNotesPage]],
    provider_rejected: dex.StepTarget[QueryResult[DealNotesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DealNotesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DealNotesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DealNotesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDealNotesInput, DealNotesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_deal_notes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_deal_notes_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_deal_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDealNoteInput],
    found: dex.StepTarget[QueryResult[DealNoteMetadata]],
    not_found: dex.StepTarget[QueryResult[DealNoteMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DealNoteMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DealNoteMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[DealNoteMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DealNoteMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDealNoteInput, DealNoteMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_deal_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_deal_note_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_account_contacts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAccountContactsInput],
    listed: dex.StepTarget[QueryResult[AccountContactsPage]],
    provider_rejected: dex.StepTarget[QueryResult[AccountContactsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountContactsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountContactsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountContactsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAccountContactsInput, AccountContactsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_account_contacts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_account_contacts_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_account_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAccountContactInput],
    found: dex.StepTarget[QueryResult[AccountContactAssociation]],
    not_found: dex.StepTarget[QueryResult[AccountContactAssociation]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AccountContactAssociation]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AccountContactAssociation]] | None = None,
    defect: dex.StepTarget[QueryResult[AccountContactAssociation]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AccountContactAssociation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAccountContactInput, AccountContactAssociation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_account_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_account_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_contact_list_memberships_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactListMembershipsInput],
    listed: dex.StepTarget[QueryResult[ContactListMembershipsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ContactListMembershipsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactListMembershipsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactListMembershipsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactListMembershipsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactListMembershipsInput, ContactListMembershipsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_contact_list_memberships"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_contact_list_memberships_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_contact_tags_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListContactTagsInput],
    listed: dex.StepTarget[QueryResult[ContactTagAssociations]],
    not_found: dex.StepTarget[QueryResult[ContactTagAssociations]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ContactTagAssociations]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ContactTagAssociations]] | None = None,
    defect: dex.StepTarget[QueryResult[ContactTagAssociations]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ContactTagAssociations]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListContactTagsInput, ContactTagAssociations]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_list_contact_tags_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_connections_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListConnectionsInput],
    listed: dex.StepTarget[QueryResult[ConnectionsPage]],
    provider_rejected: dex.StepTarget[QueryResult[ConnectionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ConnectionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ConnectionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ConnectionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListConnectionsInput, ConnectionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_connections"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_connections_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_connection_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetConnectionInput],
    found: dex.StepTarget[QueryResult[ConnectionMetadata]],
    not_found: dex.StepTarget[QueryResult[ConnectionMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ConnectionMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ConnectionMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[ConnectionMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ConnectionMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetConnectionInput, ConnectionMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_connection"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_connection_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_deals_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDealsInput],
    listed: dex.StepTarget[QueryResult[DealsPage]],
    provider_rejected: dex.StepTarget[QueryResult[DealsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DealsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DealsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DealsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDealsInput, DealsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_deals"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_deals_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDealInput],
    found: dex.StepTarget[QueryResult[DealMetadata]],
    not_found: dex.StepTarget[QueryResult[DealMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DealMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DealMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[DealMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DealMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDealInput, DealMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_get_deal_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_ecommerce_customers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEcommerceCustomersInput],
    listed: dex.StepTarget[QueryResult[EcommerceCustomersPage]],
    provider_rejected: dex.StepTarget[QueryResult[EcommerceCustomersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EcommerceCustomersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EcommerceCustomersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EcommerceCustomersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEcommerceCustomersInput, EcommerceCustomersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ecommerce_customers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ecommerce_customers_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_ecommerce_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEcommerceCustomerInput],
    found: dex.StepTarget[QueryResult[EcommerceCustomerMetadata]],
    not_found: dex.StepTarget[QueryResult[EcommerceCustomerMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EcommerceCustomerMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EcommerceCustomerMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[EcommerceCustomerMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EcommerceCustomerMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEcommerceCustomerInput, EcommerceCustomerMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ecommerce_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ecommerce_customer_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_ecommerce_orders_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEcommerceOrdersInput],
    listed: dex.StepTarget[QueryResult[EcommerceOrdersPage]],
    provider_rejected: dex.StepTarget[QueryResult[EcommerceOrdersPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EcommerceOrdersPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EcommerceOrdersPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EcommerceOrdersPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEcommerceOrdersInput, EcommerceOrdersPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ecommerce_orders"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ecommerce_orders_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_ecommerce_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEcommerceOrderInput],
    found: dex.StepTarget[QueryResult[EcommerceOrderMetadata]],
    not_found: dex.StepTarget[QueryResult[EcommerceOrderMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EcommerceOrderMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EcommerceOrderMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[EcommerceOrderMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EcommerceOrderMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEcommerceOrderInput, EcommerceOrderMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ecommerce_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ecommerce_order_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_ecommerce_order_products_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEcommerceOrderProductsInput],
    listed: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]],
    provider_rejected: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EcommerceOrderProductsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEcommerceOrderProductsInput, EcommerceOrderProductsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_ecommerce_order_products"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_ecommerce_order_products_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_get_ecommerce_order_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEcommerceOrderProductInput],
    found: dex.StepTarget[QueryResult[EcommerceOrderProductMetadata]],
    not_found: dex.StepTarget[QueryResult[EcommerceOrderProductMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EcommerceOrderProductMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EcommerceOrderProductMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[EcommerceOrderProductMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EcommerceOrderProductMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEcommerceOrderProductInput, EcommerceOrderProductMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_ecommerce_order_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_ecommerce_order_product_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_list_products_for_ecommerce_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListProductsForEcommerceOrderInput],
    listed: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]],
    not_found: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EcommerceOrderProductsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EcommerceOrderProductsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_products_for_ecommerce_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_products_for_ecommerce_order_step, '__module__', 'dex_connectors.activecampaign.steps')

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
    invalid_response: dex.StepTarget[MutationResult[AccountDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[AccountDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AccountDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAccountInput, AccountDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_account"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_account_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_delete_account_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteAccountContactInput],
    deleted: dex.StepTarget[MutationResult[AccountContactDeletion]],
    provider_rejected: dex.StepTarget[MutationResult[AccountContactDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AccountContactDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[AccountContactDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AccountContactDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteAccountContactInput, AccountContactDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_account_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_account_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_delete_connection_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteConnectionInput],
    deleted: dex.StepTarget[MutationResult[ConnectionDeletion]],
    provider_rejected: dex.StepTarget[MutationResult[ConnectionDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ConnectionDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[ConnectionDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ConnectionDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteConnectionInput, ConnectionDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_connection"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_connection_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_delete_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteDealInput],
    deleted: dex.StepTarget[MutationResult[DealDeletion]],
    provider_rejected: dex.StepTarget[MutationResult[DealDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DealDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[DealDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DealDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteDealInput, DealDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_deal"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_deal_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_delete_ecommerce_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteEcommerceCustomerInput],
    deleted: dex.StepTarget[MutationResult[EcommerceCustomerDeletion]],
    provider_rejected: dex.StepTarget[MutationResult[EcommerceCustomerDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EcommerceCustomerDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[EcommerceCustomerDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EcommerceCustomerDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteEcommerceCustomerInput, EcommerceCustomerDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_ecommerce_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_ecommerce_customer_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_delete_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteTagInput],
    deleted: dex.StepTarget[MutationResult[TagDeletion]],
    provider_rejected: dex.StepTarget[MutationResult[TagDeletion]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TagDeletion]] | None = None,
    defect: dex.StepTarget[MutationResult[TagDeletion]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TagDeletion]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteTagInput, TagDeletion]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_tag_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_update_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAccountInput],
    updated: dex.StepTarget[MutationResult[AccountMetadata]],
    not_found: dex.StepTarget[MutationResult[AccountMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AccountMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AccountMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[AccountMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AccountMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAccountInput, AccountMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_update_account_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_update_account_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAccountContactInput],
    updated: dex.StepTarget[MutationResult[AccountContactAssociation]],
    not_found: dex.StepTarget[MutationResult[AccountContactAssociation]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AccountContactAssociation]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AccountContactAssociation]] | None = None,
    defect: dex.StepTarget[MutationResult[AccountContactAssociation]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AccountContactAssociation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAccountContactInput, AccountContactAssociation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_account_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_account_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_update_connection_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateConnectionInput],
    updated: dex.StepTarget[MutationResult[ConnectionMetadata]],
    not_found: dex.StepTarget[MutationResult[ConnectionMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ConnectionMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ConnectionMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ConnectionMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ConnectionMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateConnectionInput, ConnectionMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_connection"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_connection_step, '__module__', 'dex_connectors.activecampaign.steps')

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
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_update_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_sync_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SyncContactInput],
    synced: dex.StepTarget[MutationResult[ContactMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SyncContactInput, ContactMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "synced": synced,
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
            operation=_bound_operation(connection, "sync_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_sync_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_update_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateDealInput],
    updated: dex.StepTarget[MutationResult[DealMetadata]],
    not_found: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DealMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateDealInput, DealMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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

setattr(new_update_deal_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_update_deal_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateDealNoteInput],
    updated: dex.StepTarget[MutationResult[DealNoteMetadata]],
    not_found: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DealNoteMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateDealNoteInput, DealNoteMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_deal_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_deal_note_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_update_ecommerce_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateEcommerceCustomerInput],
    updated: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]],
    not_found: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EcommerceCustomerMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateEcommerceCustomerInput, EcommerceCustomerMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_ecommerce_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_ecommerce_customer_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_update_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTagInput],
    updated: dex.StepTarget[MutationResult[TagMetadata]],
    not_found: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TagMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTagInput, TagMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_tag_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_apply_tag_to_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ApplyTagToContactInput],
    applied: dex.StepTarget[MutationResult[ContactTagAssociation]],
    not_found: dex.StepTarget[MutationResult[ContactTagAssociation]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactTagAssociation]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactTagAssociation]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactTagAssociation]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactTagAssociation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ApplyTagToContactInput, ContactTagAssociation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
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
            operation=_bound_operation(connection, "apply_tag_to_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_apply_tag_to_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_remove_tag_from_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], RemoveTagFromContactInput],
    removed: dex.StepTarget[MutationResult[ContactTagRemoval]],
    provider_rejected: dex.StepTarget[MutationResult[ContactTagRemoval]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ContactTagRemoval]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactTagRemoval]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactTagRemoval]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, RemoveTagFromContactInput, ContactTagRemoval]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "removed": removed,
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
            operation=_bound_operation(connection, "remove_tag_from_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_remove_tag_from_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_subscribe_contact_to_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetContactListMembershipInput],
    subscribed: dex.StepTarget[MutationResult[ContactListMembership]],
    uncertain: dex.StepTarget[MutationResult[ContactListMembership]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactListMembership]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactListMembership]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactListMembership]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetContactListMembershipInput, ContactListMembership]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "subscribed": subscribed,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "subscribe_contact_to_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_subscribe_contact_to_list_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_unsubscribe_contact_from_list_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetContactListMembershipInput],
    unsubscribed: dex.StepTarget[MutationResult[ContactListMembership]],
    uncertain: dex.StepTarget[MutationResult[ContactListMembership]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ContactListMembership]] | None = None,
    defect: dex.StepTarget[MutationResult[ContactListMembership]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ContactListMembership]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetContactListMembershipInput, ContactListMembership]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "unsubscribed": unsubscribed,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "unsubscribe_contact_from_list"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_unsubscribe_contact_from_list_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_create_account_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAccountInput],
    created: dex.StepTarget[MutationResult[AccountMetadata]],
    uncertain: dex.StepTarget[MutationResult[AccountMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AccountMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[AccountMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AccountMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAccountInput, AccountMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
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

setattr(new_create_account_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_create_account_contact_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAccountContactInput],
    created: dex.StepTarget[MutationResult[AccountContactAssociation]],
    uncertain: dex.StepTarget[MutationResult[AccountContactAssociation]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AccountContactAssociation]] | None = None,
    defect: dex.StepTarget[MutationResult[AccountContactAssociation]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AccountContactAssociation]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAccountContactInput, AccountContactAssociation]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_account_contact"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_account_contact_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_create_connection_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateConnectionInput],
    created: dex.StepTarget[MutationResult[ConnectionMetadata]],
    uncertain: dex.StepTarget[MutationResult[ConnectionMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ConnectionMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[ConnectionMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ConnectionMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateConnectionInput, ConnectionMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_connection"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_connection_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_create_deal_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDealInput],
    created: dex.StepTarget[MutationResult[DealMetadata]],
    uncertain: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[DealMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DealMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDealInput, DealMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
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
            operation=_bound_operation(connection, "create_deal"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_deal_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_create_deal_note_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDealNoteInput],
    created: dex.StepTarget[MutationResult[DealNoteMetadata]],
    uncertain: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[DealNoteMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DealNoteMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDealNoteInput, DealNoteMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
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
            operation=_bound_operation(connection, "create_deal_note"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_deal_note_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_create_ecommerce_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateEcommerceCustomerInput],
    created: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]],
    uncertain: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EcommerceCustomerMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EcommerceCustomerMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateEcommerceCustomerInput, EcommerceCustomerMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_ecommerce_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_ecommerce_customer_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_create_tag_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTagInput],
    created: dex.StepTarget[MutationResult[TagMetadata]],
    uncertain: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[TagMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TagMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTagInput, TagMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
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
            operation=_bound_operation(connection, "create_tag"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_tag_step, '__module__', 'dex_connectors.activecampaign.steps')

def new_upsert_ecommerce_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertEcommerceOrderInput],
    upserted: dex.StepTarget[MutationResult[EcommerceOrderUpsertMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[EcommerceOrderUpsertMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[EcommerceOrderUpsertMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[EcommerceOrderUpsertMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("ActiveCampaign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("ActiveCampaign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("ActiveCampaign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "upserted": upserted,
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
            operation=_bound_operation(connection, "upsert_ecommerce_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_upsert_ecommerce_order_step, '__module__', 'dex_connectors.activecampaign.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
