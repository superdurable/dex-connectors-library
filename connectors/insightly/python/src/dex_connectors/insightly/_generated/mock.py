# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ContactMetadata, ContactsPage, CreateRecordInput, DeleteRecordInput, DeletedRecord, GetContactInput, GetRecordInput, ListContactsInput, ListRecordsInput, Record, RecordsPage, SearchRecordsInput, UpdateRecordInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_RECORD_DEFINITION, DEFECT, DELETED, DELETE_RECORD_DEFINITION, FOUND, GET_CONTACT_DEFINITION, GET_RECORD_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CONTACTS_DEFINITION, LIST_RECORDS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCHED, SEARCH_RECORDS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_RECORD_DEFINITION

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.insightly.insightlymock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.insightly.insightlymock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.insightly.insightlymock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.insightly.insightlymock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(ContactMetadata(id=45678, first_name='Ada', last_name='Lovelace', email_address='ada@example.com'),)))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.insightly.insightlymock")

def get_contact_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.insightly.insightlymock")

def get_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.insightly.insightlymock")

def get_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def get_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.insightly.insightlymock")

def get_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.insightly.insightlymock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.insightly.insightlymock")

def get_contact_found_default() -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, ContactMetadata(id=45678, first_name='Ada', last_name='Lovelace', email_address='ada@example.com'))

setattr(get_contact_found_default, '__module__', "dex_connectors.insightly.insightlymock")

def list_records_listed(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_records_listed, '__module__', "dex_connectors.insightly.insightlymock")

def list_records_provider_rejected(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_records_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def list_records_invalid_response(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_records_invalid_response, '__module__', "dex_connectors.insightly.insightlymock")

def list_records_defect(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_records_defect, '__module__', "dex_connectors.insightly.insightlymock")

def list_records_retry(failure: Failure, after_seconds: float = 0) -> Case[RecordsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_records_retry, '__module__', "dex_connectors.insightly.insightlymock")

def list_records_listed_leads() -> Case[RecordsPage]:
    return Case.branch_result(LISTED, RecordsPage(records=(Record(record_type='leads', id=1201, fields={'LEAD_ID': 1201, 'FIRST_NAME': 'Ada', 'LAST_NAME': 'Lovelace'}),)))

setattr(list_records_listed_leads, '__module__', "dex_connectors.insightly.insightlymock")

def get_record_found(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_record_found, '__module__', "dex_connectors.insightly.insightlymock")

def get_record_not_found(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_record_not_found, '__module__', "dex_connectors.insightly.insightlymock")

def get_record_provider_rejected(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_record_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def get_record_invalid_response(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_record_invalid_response, '__module__', "dex_connectors.insightly.insightlymock")

def get_record_defect(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_record_defect, '__module__', "dex_connectors.insightly.insightlymock")

def get_record_retry(failure: Failure, after_seconds: float = 0) -> Case[Record]:
    return Case.retry(failure, after_seconds)

setattr(get_record_retry, '__module__', "dex_connectors.insightly.insightlymock")

def get_record_found_lead() -> Case[Record]:
    return Case.branch_result(FOUND, Record(record_type='leads', id=1201, fields={'LEAD_ID': 1201, 'FIRST_NAME': 'Ada', 'LAST_NAME': 'Lovelace'}))

setattr(get_record_found_lead, '__module__', "dex_connectors.insightly.insightlymock")

def search_records_searched(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_records_searched, '__module__', "dex_connectors.insightly.insightlymock")

def search_records_provider_rejected(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_records_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def search_records_invalid_response(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_records_invalid_response, '__module__', "dex_connectors.insightly.insightlymock")

def search_records_defect(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_records_defect, '__module__', "dex_connectors.insightly.insightlymock")

def search_records_retry(failure: Failure, after_seconds: float = 0) -> Case[RecordsPage]:
    return Case.retry(failure, after_seconds)

setattr(search_records_retry, '__module__', "dex_connectors.insightly.insightlymock")

def search_records_matching_lead() -> Case[RecordsPage]:
    return Case.branch_result(SEARCHED, RecordsPage(records=(Record(record_type='leads', id=1201, fields={'LEAD_ID': 1201, 'EMAIL': 'ada@example.com'}),)))

setattr(search_records_matching_lead, '__module__', "dex_connectors.insightly.insightlymock")

def create_record_created(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_record_created, '__module__', "dex_connectors.insightly.insightlymock")

def create_record_provider_rejected(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_record_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def create_record_defect(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_record_defect, '__module__', "dex_connectors.insightly.insightlymock")

def create_record_uncertain(value: Record, failure: Failure) -> Case[Record]:
    return Case.uncertain(value, failure)

setattr(create_record_uncertain, '__module__', "dex_connectors.insightly.insightlymock")

def create_record_retry(failure: Failure, after_seconds: float = 0) -> Case[Record]:
    return Case.retry(failure, after_seconds)

setattr(create_record_retry, '__module__', "dex_connectors.insightly.insightlymock")

def create_record_created_lead() -> Case[Record]:
    return Case.branch_result(CREATED, Record(record_type='leads', id=1201, fields={'LEAD_ID': 1201, 'FIRST_NAME': 'Ada', 'LAST_NAME': 'Lovelace'}))

setattr(create_record_created_lead, '__module__', "dex_connectors.insightly.insightlymock")

def update_record_updated(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_record_updated, '__module__', "dex_connectors.insightly.insightlymock")

def update_record_not_found(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_record_not_found, '__module__', "dex_connectors.insightly.insightlymock")

def update_record_provider_rejected(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_record_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def update_record_invalid_response(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_record_invalid_response, '__module__', "dex_connectors.insightly.insightlymock")

def update_record_defect(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_record_defect, '__module__', "dex_connectors.insightly.insightlymock")

def update_record_retry(failure: Failure, after_seconds: float = 0) -> Case[Record]:
    return Case.retry(failure, after_seconds)

setattr(update_record_retry, '__module__', "dex_connectors.insightly.insightlymock")

def update_record_updated_lead() -> Case[Record]:
    return Case.branch_result(UPDATED, Record(record_type='leads', id=1201, fields={'LEAD_ID': 1201, 'FIRST_NAME': 'Ada', 'LAST_NAME': 'Byron'}))

setattr(update_record_updated_lead, '__module__', "dex_connectors.insightly.insightlymock")

def delete_record_deleted(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_record_deleted, '__module__', "dex_connectors.insightly.insightlymock")

def delete_record_provider_rejected(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_record_provider_rejected, '__module__', "dex_connectors.insightly.insightlymock")

def delete_record_defect(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_record_defect, '__module__', "dex_connectors.insightly.insightlymock")

def delete_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_record_retry, '__module__', "dex_connectors.insightly.insightlymock")

def delete_record_deleted_lead() -> Case[DeletedRecord]:
    return Case.branch_result(DELETED, DeletedRecord(record_type='leads', id=1201))

setattr(delete_record_deleted_lead, '__module__', "dex_connectors.insightly.insightlymock")


class Mock:

    def __init__(self, connection_name: str = "insightly") -> None:
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.get_contact_script: Query[GetContactInput, ContactMetadata] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.list_records_script: Query[ListRecordsInput, RecordsPage] = Query(LIST_RECORDS_DEFINITION)
        self.list_records_script.default(list_records_listed_leads())
        self.get_record_script: Query[GetRecordInput, Record] = Query(GET_RECORD_DEFINITION)
        self.get_record_script.default(get_record_found_lead())
        self.search_records_script: Query[SearchRecordsInput, RecordsPage] = Query(SEARCH_RECORDS_DEFINITION)
        self.search_records_script.default(search_records_matching_lead())
        self.create_record_script: Mutation[CreateRecordInput, Record] = Mutation(CREATE_RECORD_DEFINITION)
        self.create_record_script.default(create_record_created_lead())
        self.update_record_script: Mutation[UpdateRecordInput, Record] = Mutation(UPDATE_RECORD_DEFINITION)
        self.update_record_script.default(update_record_updated_lead())
        self.delete_record_script: Mutation[DeleteRecordInput, DeletedRecord] = Mutation(DELETE_RECORD_DEFINITION)
        self.delete_record_script.default(delete_record_deleted_lead())
        self._connection = new_connection_with_operations(
            list_contacts=self.list_contacts_script,
            get_contact=self.get_contact_script,
            list_records=self.list_records_script,
            get_record=self.get_record_script,
            search_records=self.search_records_script,
            create_record=self.create_record_script,
            update_record=self.update_record_script,
            delete_record=self.delete_record_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.insightly.insightlymock")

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
    "list_records_listed",
    "list_records_provider_rejected",
    "list_records_invalid_response",
    "list_records_defect",
    "list_records_retry",
    "list_records_listed_leads",
    "get_record_found",
    "get_record_not_found",
    "get_record_provider_rejected",
    "get_record_invalid_response",
    "get_record_defect",
    "get_record_retry",
    "get_record_found_lead",
    "search_records_searched",
    "search_records_provider_rejected",
    "search_records_invalid_response",
    "search_records_defect",
    "search_records_retry",
    "search_records_matching_lead",
    "create_record_created",
    "create_record_provider_rejected",
    "create_record_defect",
    "create_record_uncertain",
    "create_record_retry",
    "create_record_created_lead",
    "update_record_updated",
    "update_record_not_found",
    "update_record_provider_rejected",
    "update_record_invalid_response",
    "update_record_defect",
    "update_record_retry",
    "update_record_updated_lead",
    "delete_record_deleted",
    "delete_record_provider_rejected",
    "delete_record_defect",
    "delete_record_retry",
    "delete_record_deleted_lead",
]
