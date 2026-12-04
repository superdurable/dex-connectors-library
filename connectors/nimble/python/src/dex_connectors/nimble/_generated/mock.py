# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ContactFieldValue, ContactIDsPage, ContactMetadata, ContactNote, ContactNotesPage, CreateContactInput, CreateContactNoteInput, DeleteContactInput, DeleteContactNoteInput, DeletedContact, DeletedContactNote, GetContactInput, GetContactNoteInput, ListContactIDsInput, ListContactNotesInput, SearchContactIDsInput, UpdateContactInput, UpdateContactNoteInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_CONTACT_DEFINITION, CREATE_CONTACT_NOTE_DEFINITION, DEFECT, DELETED, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_NOTE_DEFINITION, FOUND, GET_CONTACT_DEFINITION, GET_CONTACT_NOTE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CONTACT_IDS_DEFINITION, LIST_CONTACT_NOTES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCH_CONTACT_IDS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CONTACT_DEFINITION, UPDATE_CONTACT_NOTE_DEFINITION

def list_contact_ids_listed(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_ids_listed, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_ids_provider_rejected(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_ids_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_ids_invalid_response(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_ids_invalid_response, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_ids_defect(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_ids_defect, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_ids_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactIDsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_ids_retry, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_ids_listed_default() -> Case[ContactIDsPage]:
    return Case.branch_result(LISTED, ContactIDsPage(ids=('5049fb849b85f669e40000dc',), page=1, pages=1, per_page=20, total=1))

setattr(list_contact_ids_listed_default, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_found_default() -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, ContactMetadata(id='5049fb849b85f669e40000dc', first_name='Ada', last_name='Lovelace', email_address='ada@example.com'))

setattr(get_contact_found_default, '__module__', "dex_connectors.nimble.nimblemock")

def search_contact_ids_listed(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_contact_ids_listed, '__module__', "dex_connectors.nimble.nimblemock")

def search_contact_ids_provider_rejected(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_contact_ids_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def search_contact_ids_invalid_response(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_contact_ids_invalid_response, '__module__', "dex_connectors.nimble.nimblemock")

def search_contact_ids_defect(value: ContactIDsPage, failure: Failure | None = None) -> Case[ContactIDsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_contact_ids_defect, '__module__', "dex_connectors.nimble.nimblemock")

def search_contact_ids_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactIDsPage]:
    return Case.retry(failure, after_seconds)

setattr(search_contact_ids_retry, '__module__', "dex_connectors.nimble.nimblemock")

def search_contact_ids_listed_default() -> Case[ContactIDsPage]:
    return Case.branch_result(LISTED, ContactIDsPage(ids=('5049fb849b85f669e40000dc',), page=1, pages=1, per_page=20, total=1))

setattr(search_contact_ids_listed_default, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_created(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_uncertain(value: ContactMetadata, failure: Failure) -> Case[ContactMetadata]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_created_default() -> Case[ContactMetadata]:
    return Case.branch_result(CREATED, ContactMetadata(id='5049fb849b85f669e40000dc', first_name='Ada', last_name='Lovelace', email_address='ada@example.com'))

setattr(create_contact_created_default, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_updated(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_updated_default() -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, ContactMetadata(id='5049fb849b85f669e40000dc', first_name='Ada', last_name='Lovelace', email_address='ada@example.com'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_deleted(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_not_found(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_provider_rejected(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_defect(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContact]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_deleted_default() -> Case[DeletedContact]:
    return Case.branch_result(DELETED, DeletedContact(contact_id='5049fb849b85f669e40000dc'))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_notes_listed(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_notes_listed, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_notes_not_found(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_contact_notes_not_found, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_notes_provider_rejected(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_notes_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_notes_invalid_response(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_notes_invalid_response, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_notes_defect(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_notes_defect, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNotesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_notes_retry, '__module__', "dex_connectors.nimble.nimblemock")

def list_contact_notes_listed_default() -> Case[ContactNotesPage]:
    return Case.branch_result(LISTED, ContactNotesPage(notes=(ContactNote(id='5049fb849b85f669e40000dd', note='Call next week', note_preview='Call next week'),), page=1, pages=1, per_page=20, total=1))

setattr(list_contact_notes_listed_default, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_note_found(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_note_found, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_note_not_found(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_note_not_found, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_note_provider_rejected(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_note_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_note_invalid_response(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_note_invalid_response, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_note_defect(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_note_defect, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNote]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_note_retry, '__module__', "dex_connectors.nimble.nimblemock")

def get_contact_note_found_default() -> Case[ContactNote]:
    return Case.branch_result(FOUND, ContactNote(id='5049fb849b85f669e40000dd', note='Call next week', note_preview='Call next week'))

setattr(get_contact_note_found_default, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_note_created(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_note_created, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_note_provider_rejected(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_note_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_note_defect(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_note_defect, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_note_uncertain(value: ContactNote, failure: Failure) -> Case[ContactNote]:
    return Case.uncertain(value, failure)

setattr(create_contact_note_uncertain, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNote]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_note_retry, '__module__', "dex_connectors.nimble.nimblemock")

def create_contact_note_created_default() -> Case[ContactNote]:
    return Case.branch_result(CREATED, ContactNote(id='5049fb849b85f669e40000dd', note='Call next week', note_preview='Call next week'))

setattr(create_contact_note_created_default, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_note_updated(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_note_updated, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_note_not_found(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_note_not_found, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_note_provider_rejected(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_note_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_note_invalid_response(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_note_invalid_response, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_note_defect(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_note_defect, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNote]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_note_retry, '__module__', "dex_connectors.nimble.nimblemock")

def update_contact_note_updated_default() -> Case[ContactNote]:
    return Case.branch_result(UPDATED, ContactNote(id='5049fb849b85f669e40000dd', note='Call next week', note_preview='Call next week'))

setattr(update_contact_note_updated_default, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_note_deleted(value: DeletedContactNote, failure: Failure | None = None) -> Case[DeletedContactNote]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_note_deleted, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_note_not_found(value: DeletedContactNote, failure: Failure | None = None) -> Case[DeletedContactNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_note_not_found, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_note_provider_rejected(value: DeletedContactNote, failure: Failure | None = None) -> Case[DeletedContactNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_note_provider_rejected, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_note_defect(value: DeletedContactNote, failure: Failure | None = None) -> Case[DeletedContactNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_note_defect, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContactNote]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_note_retry, '__module__', "dex_connectors.nimble.nimblemock")

def delete_contact_note_deleted_default() -> Case[DeletedContactNote]:
    return Case.branch_result(DELETED, DeletedContactNote(note_id='5049fb849b85f669e40000dd'))

setattr(delete_contact_note_deleted_default, '__module__', "dex_connectors.nimble.nimblemock")


class Mock:

    def __init__(self, connection_name: str = "nimble") -> None:
        self.list_contact_ids_script: Query[ListContactIDsInput, ContactIDsPage] = Query(LIST_CONTACT_IDS_DEFINITION)
        self.list_contact_ids_script.default(list_contact_ids_listed_default())
        self.get_contact_script: Query[GetContactInput, ContactMetadata] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.search_contact_ids_script: Query[SearchContactIDsInput, ContactIDsPage] = Query(SEARCH_CONTACT_IDS_DEFINITION)
        self.search_contact_ids_script.default(search_contact_ids_listed_default())
        self.create_contact_script: Mutation[CreateContactInput, ContactMetadata] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_created_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactMetadata] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, DeletedContact] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self.list_contact_notes_script: Query[ListContactNotesInput, ContactNotesPage] = Query(LIST_CONTACT_NOTES_DEFINITION)
        self.list_contact_notes_script.default(list_contact_notes_listed_default())
        self.get_contact_note_script: Query[GetContactNoteInput, ContactNote] = Query(GET_CONTACT_NOTE_DEFINITION)
        self.get_contact_note_script.default(get_contact_note_found_default())
        self.create_contact_note_script: Mutation[CreateContactNoteInput, ContactNote] = Mutation(CREATE_CONTACT_NOTE_DEFINITION)
        self.create_contact_note_script.default(create_contact_note_created_default())
        self.update_contact_note_script: Mutation[UpdateContactNoteInput, ContactNote] = Mutation(UPDATE_CONTACT_NOTE_DEFINITION)
        self.update_contact_note_script.default(update_contact_note_updated_default())
        self.delete_contact_note_script: Mutation[DeleteContactNoteInput, DeletedContactNote] = Mutation(DELETE_CONTACT_NOTE_DEFINITION)
        self.delete_contact_note_script.default(delete_contact_note_deleted_default())
        self._connection = new_connection_with_operations(
            list_contact_ids=self.list_contact_ids_script,
            get_contact=self.get_contact_script,
            search_contact_ids=self.search_contact_ids_script,
            create_contact=self.create_contact_script,
            update_contact=self.update_contact_script,
            delete_contact=self.delete_contact_script,
            list_contact_notes=self.list_contact_notes_script,
            get_contact_note=self.get_contact_note_script,
            create_contact_note=self.create_contact_note_script,
            update_contact_note=self.update_contact_note_script,
            delete_contact_note=self.delete_contact_note_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.nimble.nimblemock")

__all__ = [
    "Mock",
    "list_contact_ids_listed",
    "list_contact_ids_provider_rejected",
    "list_contact_ids_invalid_response",
    "list_contact_ids_defect",
    "list_contact_ids_retry",
    "list_contact_ids_listed_default",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_default",
    "search_contact_ids_listed",
    "search_contact_ids_provider_rejected",
    "search_contact_ids_invalid_response",
    "search_contact_ids_defect",
    "search_contact_ids_retry",
    "search_contact_ids_listed_default",
    "create_contact_created",
    "create_contact_provider_rejected",
    "create_contact_defect",
    "create_contact_uncertain",
    "create_contact_retry",
    "create_contact_created_default",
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
    "list_contact_notes_listed",
    "list_contact_notes_not_found",
    "list_contact_notes_provider_rejected",
    "list_contact_notes_invalid_response",
    "list_contact_notes_defect",
    "list_contact_notes_retry",
    "list_contact_notes_listed_default",
    "get_contact_note_found",
    "get_contact_note_not_found",
    "get_contact_note_provider_rejected",
    "get_contact_note_invalid_response",
    "get_contact_note_defect",
    "get_contact_note_retry",
    "get_contact_note_found_default",
    "create_contact_note_created",
    "create_contact_note_provider_rejected",
    "create_contact_note_defect",
    "create_contact_note_uncertain",
    "create_contact_note_retry",
    "create_contact_note_created_default",
    "update_contact_note_updated",
    "update_contact_note_not_found",
    "update_contact_note_provider_rejected",
    "update_contact_note_invalid_response",
    "update_contact_note_defect",
    "update_contact_note_retry",
    "update_contact_note_updated_default",
    "delete_contact_note_deleted",
    "delete_contact_note_not_found",
    "delete_contact_note_provider_rejected",
    "delete_contact_note_defect",
    "delete_contact_note_retry",
    "delete_contact_note_deleted_default",
]
