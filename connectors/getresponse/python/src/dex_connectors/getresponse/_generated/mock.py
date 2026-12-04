# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ContactMetadata, ContactsPage, CreateContactInput, CreateContactOutput, DeleteContactInput, DeleteContactOutput, GetContactInput, ListContactsInput, UpdateContactInput
from .definitions import CONNECTOR_ID, ACCEPTED, CREATE_CONTACT_DEFINITION, DEFECT, DELETED, DELETE_CONTACT_DEFINITION, FOUND, GET_CONTACT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CONTACTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_CONTACT_DEFINITION

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.getresponse.getresponsemock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.getresponse.getresponsemock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.getresponse.getresponsemock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.getresponse.getresponsemock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.getresponse.getresponsemock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(ContactMetadata(contact_id='abc123', email='ada@example.com', name='Ada Lovelace'),), page=1, per_page=20))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.getresponse.getresponsemock")

def get_contact_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.getresponse.getresponsemock")

def get_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.getresponse.getresponsemock")

def get_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.getresponse.getresponsemock")

def get_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.getresponse.getresponsemock")

def get_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.getresponse.getresponsemock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.getresponse.getresponsemock")

def get_contact_found_default() -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, ContactMetadata(contact_id='abc123', email='ada@example.com', name='Ada Lovelace'))

setattr(get_contact_found_default, '__module__', "dex_connectors.getresponse.getresponsemock")

def create_contact_accepted(value: CreateContactOutput, failure: Failure | None = None) -> Case[CreateContactOutput]:
    return Case.branch_result(ACCEPTED, value, failure)

setattr(create_contact_accepted, '__module__', "dex_connectors.getresponse.getresponsemock")

def create_contact_provider_rejected(value: CreateContactOutput, failure: Failure | None = None) -> Case[CreateContactOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.getresponse.getresponsemock")

def create_contact_defect(value: CreateContactOutput, failure: Failure | None = None) -> Case[CreateContactOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.getresponse.getresponsemock")

def create_contact_uncertain(value: CreateContactOutput, failure: Failure) -> Case[CreateContactOutput]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.getresponse.getresponsemock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateContactOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.getresponse.getresponsemock")

def create_contact_accepted_default() -> Case[CreateContactOutput]:
    return Case.branch_result(ACCEPTED, CreateContactOutput(email='ada@example.com', campaign_id='abc123'))

setattr(create_contact_accepted_default, '__module__', "dex_connectors.getresponse.getresponsemock")

def update_contact_updated(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.getresponse.getresponsemock")

def update_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.getresponse.getresponsemock")

def update_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.getresponse.getresponsemock")

def update_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.getresponse.getresponsemock")

def update_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.getresponse.getresponsemock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.getresponse.getresponsemock")

def update_contact_updated_default() -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, ContactMetadata(contact_id='abc123', email='ada@example.com', name='Ada Byron'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.getresponse.getresponsemock")

def delete_contact_deleted(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.getresponse.getresponsemock")

def delete_contact_not_found(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.getresponse.getresponsemock")

def delete_contact_provider_rejected(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.getresponse.getresponsemock")

def delete_contact_defect(value: DeleteContactOutput, failure: Failure | None = None) -> Case[DeleteContactOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.getresponse.getresponsemock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteContactOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.getresponse.getresponsemock")

def delete_contact_deleted_default() -> Case[DeleteContactOutput]:
    return Case.branch_result(DELETED, DeleteContactOutput(contact_id='abc123'))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.getresponse.getresponsemock")


class Mock:

    def __init__(self, connection_name: str = "getresponse") -> None:
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.get_contact_script: Query[GetContactInput, ContactMetadata] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.create_contact_script: Mutation[CreateContactInput, CreateContactOutput] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_accepted_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactMetadata] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, DeleteContactOutput] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self._connection = new_connection_with_operations(
            list_contacts=self.list_contacts_script,
            get_contact=self.get_contact_script,
            create_contact=self.create_contact_script,
            update_contact=self.update_contact_script,
            delete_contact=self.delete_contact_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.getresponse.getresponsemock")

__all__ = [
    "Mock",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_listed_default",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_default",
    "create_contact_accepted",
    "create_contact_provider_rejected",
    "create_contact_defect",
    "create_contact_uncertain",
    "create_contact_retry",
    "create_contact_accepted_default",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_invalid_response",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_updated_default",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
]
