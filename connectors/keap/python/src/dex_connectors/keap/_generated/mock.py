# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CompaniesPage, CompanyDeletion, CompanyIDInput, CompanyNameInput, CompanyProfile, ContactDeletion, ContactNote, ContactNoteDeletion, ContactNoteIDInput, ContactNotesPage, ContactProfile, ContactTag, ContactTagChange, ContactTagInput, ContactTagsPage, ContactsPage, CreateContactNoteInput, CreateEmailRecordInput, CreateOrderInput, CreateProductInput, EmailRecord, EmailRecordDeletion, EmailRecordIDInput, EmailSendReceipt, EmailsPage, FileDeletion, FileIDInput, FileMetadata, FilesPage, GetContactInput, ListCompaniesInput, ListContactNotesInput, ListContactTagsInput, ListContactsInput, ListEmailsInput, ListFilesInput, ListOrdersInput, ListProductsInput, OrderDeletion, OrderIDInput, OrderProfile, OrdersPage, ProductDeletion, ProductIDInput, ProductProfile, ProductsPage, SendEmailInput, UpdateCompanyInput, UpdateContactNoteInput, UpdateOrderTitleInput, UpdateProductInput, UpsertContactInput
from .definitions import CONNECTOR_ID, APPLIED, APPLY_CONTACT_TAG_DEFINITION, CREATED, CREATE_COMPANY_DEFINITION, CREATE_CONTACT_NOTE_DEFINITION, CREATE_EMAIL_RECORD_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PRODUCT_DEFINITION, DEFECT, DELETED, DELETE_COMPANY_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_NOTE_DEFINITION, DELETE_EMAIL_RECORD_DEFINITION, DELETE_FILE_DEFINITION, DELETE_ORDER_DEFINITION, DELETE_PRODUCT_DEFINITION, FOUND, GET_COMPANY_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_NOTE_DEFINITION, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COMPANIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_NOTES_DEFINITION, LIST_CONTACT_TAGS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_FILES_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_CONTACT_TAG_DEFINITION, SEND_EMAIL_DEFINITION, SENT, UNCERTAIN, UPDATED, UPDATE_COMPANY_DEFINITION, UPDATE_CONTACT_NOTE_DEFINITION, UPDATE_ORDER_TITLE_DEFINITION, UPDATE_PRODUCT_DEFINITION, UPSERTED, UPSERT_CONTACT_DEFINITION

def get_contact_found(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.keap.keapmock")

def get_contact_not_found(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.keap.keapmock")

def get_contact_provider_rejected(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def get_contact_invalid_response(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def get_contact_defect(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.keap.keapmock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.keap.keapmock")

def get_contact_found_default() -> Case[ContactProfile]:
    return Case.branch_result(FOUND, ContactProfile(id='123', given_name='Example', family_name='Contact'))

setattr(get_contact_found_default, '__module__', "dex_connectors.keap.keapmock")

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.keap.keapmock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.keap.keapmock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.keap.keapmock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(ContactProfile(id='123', given_name='Example', family_name='Contact'),), next_page_token=''))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.keap.keapmock")

def upsert_contact_upserted(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_contact_upserted, '__module__', "dex_connectors.keap.keapmock")

def upsert_contact_provider_rejected(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_contact_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def upsert_contact_invalid_response(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_contact_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def upsert_contact_defect(value: ContactProfile, failure: Failure | None = None) -> Case[ContactProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_contact_defect, '__module__', "dex_connectors.keap.keapmock")

def upsert_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactProfile]:
    return Case.retry(failure, after_seconds)

setattr(upsert_contact_retry, '__module__', "dex_connectors.keap.keapmock")

def upsert_contact_upserted_default() -> Case[ContactProfile]:
    return Case.branch_result(UPSERTED, ContactProfile(id='123', given_name='Example', family_name='Contact'))

setattr(upsert_contact_upserted_default, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_deleted(value: ContactDeletion, failure: Failure | None = None) -> Case[ContactDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_not_found(value: ContactDeletion, failure: Failure | None = None) -> Case[ContactDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_provider_rejected(value: ContactDeletion, failure: Failure | None = None) -> Case[ContactDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_invalid_response(value: ContactDeletion, failure: Failure | None = None) -> Case[ContactDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_contact_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_defect(value: ContactDeletion, failure: Failure | None = None) -> Case[ContactDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_deleted_default() -> Case[ContactDeletion]:
    return Case.branch_result(DELETED, ContactDeletion(contact_id='123', deleted=True))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.keap.keapmock")

def get_company_found(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_company_found, '__module__', "dex_connectors.keap.keapmock")

def get_company_not_found(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_company_not_found, '__module__', "dex_connectors.keap.keapmock")

def get_company_provider_rejected(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_company_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def get_company_invalid_response(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_company_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def get_company_defect(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_company_defect, '__module__', "dex_connectors.keap.keapmock")

def get_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_company_retry, '__module__', "dex_connectors.keap.keapmock")

def get_company_found_default() -> Case[CompanyProfile]:
    return Case.branch_result(FOUND, CompanyProfile(id='321', name='Example Company'))

setattr(get_company_found_default, '__module__', "dex_connectors.keap.keapmock")

def list_companies_listed(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_companies_listed, '__module__', "dex_connectors.keap.keapmock")

def list_companies_provider_rejected(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_companies_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_companies_invalid_response(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_companies_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_companies_defect(value: CompaniesPage, failure: Failure | None = None) -> Case[CompaniesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_companies_defect, '__module__', "dex_connectors.keap.keapmock")

def list_companies_retry(failure: Failure, after_seconds: float = 0) -> Case[CompaniesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_companies_retry, '__module__', "dex_connectors.keap.keapmock")

def list_companies_listed_default() -> Case[CompaniesPage]:
    return Case.branch_result(LISTED, CompaniesPage(companies=(CompanyProfile(id='321', name='Example Company'),), next_page_token=''))

setattr(list_companies_listed_default, '__module__', "dex_connectors.keap.keapmock")

def create_company_created(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_company_created, '__module__', "dex_connectors.keap.keapmock")

def create_company_provider_rejected(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_company_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def create_company_uncertain(value: CompanyProfile, failure: Failure) -> Case[CompanyProfile]:
    return Case.uncertain(value, failure)

setattr(create_company_uncertain, '__module__', "dex_connectors.keap.keapmock")

def create_company_defect(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_company_defect, '__module__', "dex_connectors.keap.keapmock")

def create_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_company_retry, '__module__', "dex_connectors.keap.keapmock")

def create_company_created_default() -> Case[CompanyProfile]:
    return Case.branch_result(CREATED, CompanyProfile(id='321', name='Example Company'))

setattr(create_company_created_default, '__module__', "dex_connectors.keap.keapmock")

def update_company_updated(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_company_updated, '__module__', "dex_connectors.keap.keapmock")

def update_company_not_found(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_company_not_found, '__module__', "dex_connectors.keap.keapmock")

def update_company_provider_rejected(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_company_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def update_company_invalid_response(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_company_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def update_company_defect(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_company_defect, '__module__', "dex_connectors.keap.keapmock")

def update_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_company_retry, '__module__', "dex_connectors.keap.keapmock")

def update_company_updated_default() -> Case[CompanyProfile]:
    return Case.branch_result(UPDATED, CompanyProfile(id='321', name='Example Company'))

setattr(update_company_updated_default, '__module__', "dex_connectors.keap.keapmock")

def delete_company_deleted(value: CompanyDeletion, failure: Failure | None = None) -> Case[CompanyDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_company_deleted, '__module__', "dex_connectors.keap.keapmock")

def delete_company_not_found(value: CompanyDeletion, failure: Failure | None = None) -> Case[CompanyDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_company_not_found, '__module__', "dex_connectors.keap.keapmock")

def delete_company_provider_rejected(value: CompanyDeletion, failure: Failure | None = None) -> Case[CompanyDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_company_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def delete_company_invalid_response(value: CompanyDeletion, failure: Failure | None = None) -> Case[CompanyDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_company_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def delete_company_defect(value: CompanyDeletion, failure: Failure | None = None) -> Case[CompanyDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_company_defect, '__module__', "dex_connectors.keap.keapmock")

def delete_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_company_retry, '__module__', "dex_connectors.keap.keapmock")

def delete_company_deleted_default() -> Case[CompanyDeletion]:
    return Case.branch_result(DELETED, CompanyDeletion(company_id='321', deleted=True))

setattr(delete_company_deleted_default, '__module__', "dex_connectors.keap.keapmock")

def get_contact_note_found(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_note_found, '__module__', "dex_connectors.keap.keapmock")

def get_contact_note_not_found(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_note_not_found, '__module__', "dex_connectors.keap.keapmock")

def get_contact_note_provider_rejected(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_note_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def get_contact_note_invalid_response(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_note_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def get_contact_note_defect(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_note_defect, '__module__', "dex_connectors.keap.keapmock")

def get_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNote]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_note_retry, '__module__', "dex_connectors.keap.keapmock")

def get_contact_note_found_default() -> Case[ContactNote]:
    return Case.branch_result(FOUND, ContactNote(id='456', contact_id='123', title='Example note', text='Example details'))

setattr(get_contact_note_found_default, '__module__', "dex_connectors.keap.keapmock")

def list_contact_notes_listed(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_notes_listed, '__module__', "dex_connectors.keap.keapmock")

def list_contact_notes_not_found(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_contact_notes_not_found, '__module__', "dex_connectors.keap.keapmock")

def list_contact_notes_provider_rejected(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_notes_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_contact_notes_invalid_response(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_notes_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_contact_notes_defect(value: ContactNotesPage, failure: Failure | None = None) -> Case[ContactNotesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_notes_defect, '__module__', "dex_connectors.keap.keapmock")

def list_contact_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNotesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_notes_retry, '__module__', "dex_connectors.keap.keapmock")

def list_contact_notes_listed_default() -> Case[ContactNotesPage]:
    return Case.branch_result(LISTED, ContactNotesPage(notes=(ContactNote(id='456', contact_id='123', title='Example note', text='Example details'),), next_page_token=''))

setattr(list_contact_notes_listed_default, '__module__', "dex_connectors.keap.keapmock")

def create_contact_note_created(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_note_created, '__module__', "dex_connectors.keap.keapmock")

def create_contact_note_provider_rejected(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_note_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def create_contact_note_uncertain(value: ContactNote, failure: Failure) -> Case[ContactNote]:
    return Case.uncertain(value, failure)

setattr(create_contact_note_uncertain, '__module__', "dex_connectors.keap.keapmock")

def create_contact_note_defect(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_note_defect, '__module__', "dex_connectors.keap.keapmock")

def create_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNote]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_note_retry, '__module__', "dex_connectors.keap.keapmock")

def create_contact_note_created_default() -> Case[ContactNote]:
    return Case.branch_result(CREATED, ContactNote(id='456', contact_id='123', title='Example note', text='Example details'))

setattr(create_contact_note_created_default, '__module__', "dex_connectors.keap.keapmock")

def update_contact_note_updated(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_note_updated, '__module__', "dex_connectors.keap.keapmock")

def update_contact_note_not_found(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_note_not_found, '__module__', "dex_connectors.keap.keapmock")

def update_contact_note_provider_rejected(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_note_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def update_contact_note_invalid_response(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_note_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def update_contact_note_defect(value: ContactNote, failure: Failure | None = None) -> Case[ContactNote]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_note_defect, '__module__', "dex_connectors.keap.keapmock")

def update_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNote]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_note_retry, '__module__', "dex_connectors.keap.keapmock")

def update_contact_note_updated_default() -> Case[ContactNote]:
    return Case.branch_result(UPDATED, ContactNote(id='456', contact_id='123', title='Example note', text='Example details'))

setattr(update_contact_note_updated_default, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_note_deleted(value: ContactNoteDeletion, failure: Failure | None = None) -> Case[ContactNoteDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_note_deleted, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_note_not_found(value: ContactNoteDeletion, failure: Failure | None = None) -> Case[ContactNoteDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_note_not_found, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_note_provider_rejected(value: ContactNoteDeletion, failure: Failure | None = None) -> Case[ContactNoteDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_note_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_note_invalid_response(value: ContactNoteDeletion, failure: Failure | None = None) -> Case[ContactNoteDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_contact_note_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_note_defect(value: ContactNoteDeletion, failure: Failure | None = None) -> Case[ContactNoteDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_note_defect, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_note_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactNoteDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_note_retry, '__module__', "dex_connectors.keap.keapmock")

def delete_contact_note_deleted_default() -> Case[ContactNoteDeletion]:
    return Case.branch_result(DELETED, ContactNoteDeletion(contact_id='123', note_id='456', deleted=True))

setattr(delete_contact_note_deleted_default, '__module__', "dex_connectors.keap.keapmock")

def list_contact_tags_listed(value: ContactTagsPage, failure: Failure | None = None) -> Case[ContactTagsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_tags_listed, '__module__', "dex_connectors.keap.keapmock")

def list_contact_tags_not_found(value: ContactTagsPage, failure: Failure | None = None) -> Case[ContactTagsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_contact_tags_not_found, '__module__', "dex_connectors.keap.keapmock")

def list_contact_tags_provider_rejected(value: ContactTagsPage, failure: Failure | None = None) -> Case[ContactTagsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_tags_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_contact_tags_invalid_response(value: ContactTagsPage, failure: Failure | None = None) -> Case[ContactTagsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_tags_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_contact_tags_defect(value: ContactTagsPage, failure: Failure | None = None) -> Case[ContactTagsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_tags_defect, '__module__', "dex_connectors.keap.keapmock")

def list_contact_tags_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactTagsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_tags_retry, '__module__', "dex_connectors.keap.keapmock")

def list_contact_tags_listed_default() -> Case[ContactTagsPage]:
    return Case.branch_result(LISTED, ContactTagsPage(tags=(ContactTag(id='567', name='Example tag'),), next_page_token=''))

setattr(list_contact_tags_listed_default, '__module__', "dex_connectors.keap.keapmock")

def apply_contact_tag_applied(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(APPLIED, value, failure)

setattr(apply_contact_tag_applied, '__module__', "dex_connectors.keap.keapmock")

def apply_contact_tag_not_found(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(apply_contact_tag_not_found, '__module__', "dex_connectors.keap.keapmock")

def apply_contact_tag_provider_rejected(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(apply_contact_tag_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def apply_contact_tag_invalid_response(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(apply_contact_tag_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def apply_contact_tag_defect(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(apply_contact_tag_defect, '__module__', "dex_connectors.keap.keapmock")

def apply_contact_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactTagChange]:
    return Case.retry(failure, after_seconds)

setattr(apply_contact_tag_retry, '__module__', "dex_connectors.keap.keapmock")

def apply_contact_tag_applied_default() -> Case[ContactTagChange]:
    return Case.branch_result(APPLIED, ContactTagChange(contact_id='123', tag_id='567', changed=True))

setattr(apply_contact_tag_applied_default, '__module__', "dex_connectors.keap.keapmock")

def remove_contact_tag_removed(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_contact_tag_removed, '__module__', "dex_connectors.keap.keapmock")

def remove_contact_tag_not_found(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(remove_contact_tag_not_found, '__module__', "dex_connectors.keap.keapmock")

def remove_contact_tag_provider_rejected(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_contact_tag_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def remove_contact_tag_invalid_response(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_contact_tag_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def remove_contact_tag_defect(value: ContactTagChange, failure: Failure | None = None) -> Case[ContactTagChange]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_contact_tag_defect, '__module__', "dex_connectors.keap.keapmock")

def remove_contact_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactTagChange]:
    return Case.retry(failure, after_seconds)

setattr(remove_contact_tag_retry, '__module__', "dex_connectors.keap.keapmock")

def remove_contact_tag_removed_default() -> Case[ContactTagChange]:
    return Case.branch_result(REMOVED, ContactTagChange(contact_id='123', tag_id='567', changed=True))

setattr(remove_contact_tag_removed_default, '__module__', "dex_connectors.keap.keapmock")

def get_order_found(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_order_found, '__module__', "dex_connectors.keap.keapmock")

def get_order_not_found(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_order_not_found, '__module__', "dex_connectors.keap.keapmock")

def get_order_provider_rejected(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_order_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def get_order_invalid_response(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_order_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def get_order_defect(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_order_defect, '__module__', "dex_connectors.keap.keapmock")

def get_order_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_order_retry, '__module__', "dex_connectors.keap.keapmock")

def get_order_found_default() -> Case[OrderProfile]:
    return Case.branch_result(FOUND, OrderProfile(id='678', title='Example order', status='DRAFT'))

setattr(get_order_found_default, '__module__', "dex_connectors.keap.keapmock")

def list_orders_listed(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_orders_listed, '__module__', "dex_connectors.keap.keapmock")

def list_orders_provider_rejected(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_orders_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_orders_invalid_response(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_orders_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_orders_defect(value: OrdersPage, failure: Failure | None = None) -> Case[OrdersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_orders_defect, '__module__', "dex_connectors.keap.keapmock")

def list_orders_retry(failure: Failure, after_seconds: float = 0) -> Case[OrdersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_orders_retry, '__module__', "dex_connectors.keap.keapmock")

def list_orders_listed_default() -> Case[OrdersPage]:
    return Case.branch_result(LISTED, OrdersPage(orders=(OrderProfile(id='678', title='Example order', status='DRAFT'),), next_page_token=''))

setattr(list_orders_listed_default, '__module__', "dex_connectors.keap.keapmock")

def create_order_created(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_order_created, '__module__', "dex_connectors.keap.keapmock")

def create_order_provider_rejected(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_order_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def create_order_uncertain(value: OrderProfile, failure: Failure) -> Case[OrderProfile]:
    return Case.uncertain(value, failure)

setattr(create_order_uncertain, '__module__', "dex_connectors.keap.keapmock")

def create_order_defect(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_order_defect, '__module__', "dex_connectors.keap.keapmock")

def create_order_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_order_retry, '__module__', "dex_connectors.keap.keapmock")

def create_order_created_default() -> Case[OrderProfile]:
    return Case.branch_result(CREATED, OrderProfile(id='678', title='Example order', status='DRAFT'))

setattr(create_order_created_default, '__module__', "dex_connectors.keap.keapmock")

def update_order_title_updated(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_order_title_updated, '__module__', "dex_connectors.keap.keapmock")

def update_order_title_not_found(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_order_title_not_found, '__module__', "dex_connectors.keap.keapmock")

def update_order_title_provider_rejected(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_order_title_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def update_order_title_invalid_response(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_order_title_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def update_order_title_defect(value: OrderProfile, failure: Failure | None = None) -> Case[OrderProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_order_title_defect, '__module__', "dex_connectors.keap.keapmock")

def update_order_title_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_order_title_retry, '__module__', "dex_connectors.keap.keapmock")

def update_order_title_updated_default() -> Case[OrderProfile]:
    return Case.branch_result(UPDATED, OrderProfile(id='678', title='Example order', status='DRAFT'))

setattr(update_order_title_updated_default, '__module__', "dex_connectors.keap.keapmock")

def delete_order_deleted(value: OrderDeletion, failure: Failure | None = None) -> Case[OrderDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_order_deleted, '__module__', "dex_connectors.keap.keapmock")

def delete_order_not_found(value: OrderDeletion, failure: Failure | None = None) -> Case[OrderDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_order_not_found, '__module__', "dex_connectors.keap.keapmock")

def delete_order_provider_rejected(value: OrderDeletion, failure: Failure | None = None) -> Case[OrderDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_order_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def delete_order_invalid_response(value: OrderDeletion, failure: Failure | None = None) -> Case[OrderDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_order_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def delete_order_defect(value: OrderDeletion, failure: Failure | None = None) -> Case[OrderDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_order_defect, '__module__', "dex_connectors.keap.keapmock")

def delete_order_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_order_retry, '__module__', "dex_connectors.keap.keapmock")

def delete_order_deleted_default() -> Case[OrderDeletion]:
    return Case.branch_result(DELETED, OrderDeletion(order_id='678', deleted=True))

setattr(delete_order_deleted_default, '__module__', "dex_connectors.keap.keapmock")

def get_product_found(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_product_found, '__module__', "dex_connectors.keap.keapmock")

def get_product_not_found(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_product_not_found, '__module__', "dex_connectors.keap.keapmock")

def get_product_provider_rejected(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_product_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def get_product_invalid_response(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_product_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def get_product_defect(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_product_defect, '__module__', "dex_connectors.keap.keapmock")

def get_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_product_retry, '__module__', "dex_connectors.keap.keapmock")

def get_product_found_default() -> Case[ProductProfile]:
    return Case.branch_result(FOUND, ProductProfile(id='901', name='Example product', sku='EXAMPLE-1', price_minor=1250))

setattr(get_product_found_default, '__module__', "dex_connectors.keap.keapmock")

def list_products_listed(value: ProductsPage, failure: Failure | None = None) -> Case[ProductsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_products_listed, '__module__', "dex_connectors.keap.keapmock")

def list_products_provider_rejected(value: ProductsPage, failure: Failure | None = None) -> Case[ProductsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_products_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_products_invalid_response(value: ProductsPage, failure: Failure | None = None) -> Case[ProductsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_products_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_products_defect(value: ProductsPage, failure: Failure | None = None) -> Case[ProductsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_products_defect, '__module__', "dex_connectors.keap.keapmock")

def list_products_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_products_retry, '__module__', "dex_connectors.keap.keapmock")

def list_products_listed_default() -> Case[ProductsPage]:
    return Case.branch_result(LISTED, ProductsPage(products=(ProductProfile(id='901', name='Example product', sku='EXAMPLE-1', price_minor=1250),), next_page_token=''))

setattr(list_products_listed_default, '__module__', "dex_connectors.keap.keapmock")

def create_product_created(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_product_created, '__module__', "dex_connectors.keap.keapmock")

def create_product_provider_rejected(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_product_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def create_product_uncertain(value: ProductProfile, failure: Failure) -> Case[ProductProfile]:
    return Case.uncertain(value, failure)

setattr(create_product_uncertain, '__module__', "dex_connectors.keap.keapmock")

def create_product_defect(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_product_defect, '__module__', "dex_connectors.keap.keapmock")

def create_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_product_retry, '__module__', "dex_connectors.keap.keapmock")

def create_product_created_default() -> Case[ProductProfile]:
    return Case.branch_result(CREATED, ProductProfile(id='901', name='Example product', sku='EXAMPLE-1', price_minor=1250))

setattr(create_product_created_default, '__module__', "dex_connectors.keap.keapmock")

def update_product_updated(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_product_updated, '__module__', "dex_connectors.keap.keapmock")

def update_product_not_found(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_product_not_found, '__module__', "dex_connectors.keap.keapmock")

def update_product_provider_rejected(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_product_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def update_product_invalid_response(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_product_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def update_product_defect(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_product_defect, '__module__', "dex_connectors.keap.keapmock")

def update_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_product_retry, '__module__', "dex_connectors.keap.keapmock")

def update_product_updated_default() -> Case[ProductProfile]:
    return Case.branch_result(UPDATED, ProductProfile(id='901', name='Example product', sku='EXAMPLE-1', price_minor=1250))

setattr(update_product_updated_default, '__module__', "dex_connectors.keap.keapmock")

def delete_product_deleted(value: ProductDeletion, failure: Failure | None = None) -> Case[ProductDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_product_deleted, '__module__', "dex_connectors.keap.keapmock")

def delete_product_not_found(value: ProductDeletion, failure: Failure | None = None) -> Case[ProductDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_product_not_found, '__module__', "dex_connectors.keap.keapmock")

def delete_product_provider_rejected(value: ProductDeletion, failure: Failure | None = None) -> Case[ProductDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_product_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def delete_product_invalid_response(value: ProductDeletion, failure: Failure | None = None) -> Case[ProductDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_product_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def delete_product_defect(value: ProductDeletion, failure: Failure | None = None) -> Case[ProductDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_product_defect, '__module__', "dex_connectors.keap.keapmock")

def delete_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_product_retry, '__module__', "dex_connectors.keap.keapmock")

def delete_product_deleted_default() -> Case[ProductDeletion]:
    return Case.branch_result(DELETED, ProductDeletion(product_id='901', deleted=True))

setattr(delete_product_deleted_default, '__module__', "dex_connectors.keap.keapmock")

def list_emails_listed(value: EmailsPage, failure: Failure | None = None) -> Case[EmailsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_emails_listed, '__module__', "dex_connectors.keap.keapmock")

def list_emails_provider_rejected(value: EmailsPage, failure: Failure | None = None) -> Case[EmailsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_emails_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_emails_invalid_response(value: EmailsPage, failure: Failure | None = None) -> Case[EmailsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_emails_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_emails_defect(value: EmailsPage, failure: Failure | None = None) -> Case[EmailsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_emails_defect, '__module__', "dex_connectors.keap.keapmock")

def list_emails_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_emails_retry, '__module__', "dex_connectors.keap.keapmock")

def list_emails_listed_default() -> Case[EmailsPage]:
    return Case.branch_result(LISTED, EmailsPage(emails=(EmailRecord(id='801', subject='Example email', contact_id='123', sent_to_address='contact@example.com'),), next_page_token=''))

setattr(list_emails_listed_default, '__module__', "dex_connectors.keap.keapmock")

def create_email_record_created(value: EmailRecord, failure: Failure | None = None) -> Case[EmailRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_email_record_created, '__module__', "dex_connectors.keap.keapmock")

def create_email_record_provider_rejected(value: EmailRecord, failure: Failure | None = None) -> Case[EmailRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_email_record_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def create_email_record_uncertain(value: EmailRecord, failure: Failure) -> Case[EmailRecord]:
    return Case.uncertain(value, failure)

setattr(create_email_record_uncertain, '__module__', "dex_connectors.keap.keapmock")

def create_email_record_defect(value: EmailRecord, failure: Failure | None = None) -> Case[EmailRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_email_record_defect, '__module__', "dex_connectors.keap.keapmock")

def create_email_record_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_email_record_retry, '__module__', "dex_connectors.keap.keapmock")

def create_email_record_created_default() -> Case[EmailRecord]:
    return Case.branch_result(CREATED, EmailRecord(id='801', subject='Example email', contact_id='123', sent_to_address='contact@example.com'))

setattr(create_email_record_created_default, '__module__', "dex_connectors.keap.keapmock")

def send_email_sent(value: EmailSendReceipt, failure: Failure | None = None) -> Case[EmailSendReceipt]:
    return Case.branch_result(SENT, value, failure)

setattr(send_email_sent, '__module__', "dex_connectors.keap.keapmock")

def send_email_provider_rejected(value: EmailSendReceipt, failure: Failure | None = None) -> Case[EmailSendReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_email_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def send_email_uncertain(value: EmailSendReceipt, failure: Failure) -> Case[EmailSendReceipt]:
    return Case.uncertain(value, failure)

setattr(send_email_uncertain, '__module__', "dex_connectors.keap.keapmock")

def send_email_defect(value: EmailSendReceipt, failure: Failure | None = None) -> Case[EmailSendReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_email_defect, '__module__', "dex_connectors.keap.keapmock")

def send_email_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailSendReceipt]:
    return Case.retry(failure, after_seconds)

setattr(send_email_retry, '__module__', "dex_connectors.keap.keapmock")

def send_email_sent_default() -> Case[EmailSendReceipt]:
    return Case.branch_result(SENT, EmailSendReceipt(contact_id='123', accepted=True))

setattr(send_email_sent_default, '__module__', "dex_connectors.keap.keapmock")

def delete_email_record_deleted(value: EmailRecordDeletion, failure: Failure | None = None) -> Case[EmailRecordDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_email_record_deleted, '__module__', "dex_connectors.keap.keapmock")

def delete_email_record_not_found(value: EmailRecordDeletion, failure: Failure | None = None) -> Case[EmailRecordDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_email_record_not_found, '__module__', "dex_connectors.keap.keapmock")

def delete_email_record_provider_rejected(value: EmailRecordDeletion, failure: Failure | None = None) -> Case[EmailRecordDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_email_record_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def delete_email_record_invalid_response(value: EmailRecordDeletion, failure: Failure | None = None) -> Case[EmailRecordDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_email_record_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def delete_email_record_defect(value: EmailRecordDeletion, failure: Failure | None = None) -> Case[EmailRecordDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_email_record_defect, '__module__', "dex_connectors.keap.keapmock")

def delete_email_record_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailRecordDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_email_record_retry, '__module__', "dex_connectors.keap.keapmock")

def delete_email_record_deleted_default() -> Case[EmailRecordDeletion]:
    return Case.branch_result(DELETED, EmailRecordDeletion(email_id='801', deleted=True))

setattr(delete_email_record_deleted_default, '__module__', "dex_connectors.keap.keapmock")

def list_files_listed(value: FilesPage, failure: Failure | None = None) -> Case[FilesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_files_listed, '__module__', "dex_connectors.keap.keapmock")

def list_files_provider_rejected(value: FilesPage, failure: Failure | None = None) -> Case[FilesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_files_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def list_files_invalid_response(value: FilesPage, failure: Failure | None = None) -> Case[FilesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_files_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def list_files_defect(value: FilesPage, failure: Failure | None = None) -> Case[FilesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_files_defect, '__module__', "dex_connectors.keap.keapmock")

def list_files_retry(failure: Failure, after_seconds: float = 0) -> Case[FilesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_files_retry, '__module__', "dex_connectors.keap.keapmock")

def list_files_listed_default() -> Case[FilesPage]:
    return Case.branch_result(LISTED, FilesPage(files=(FileMetadata(id='701', file_name='example.pdf', file_size_bytes=1024, is_public=False),), next_page_token=''))

setattr(list_files_listed_default, '__module__', "dex_connectors.keap.keapmock")

def delete_file_deleted(value: FileDeletion, failure: Failure | None = None) -> Case[FileDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_file_deleted, '__module__', "dex_connectors.keap.keapmock")

def delete_file_not_found(value: FileDeletion, failure: Failure | None = None) -> Case[FileDeletion]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_file_not_found, '__module__', "dex_connectors.keap.keapmock")

def delete_file_provider_rejected(value: FileDeletion, failure: Failure | None = None) -> Case[FileDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_file_provider_rejected, '__module__', "dex_connectors.keap.keapmock")

def delete_file_invalid_response(value: FileDeletion, failure: Failure | None = None) -> Case[FileDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_file_invalid_response, '__module__', "dex_connectors.keap.keapmock")

def delete_file_defect(value: FileDeletion, failure: Failure | None = None) -> Case[FileDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_file_defect, '__module__', "dex_connectors.keap.keapmock")

def delete_file_retry(failure: Failure, after_seconds: float = 0) -> Case[FileDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_file_retry, '__module__', "dex_connectors.keap.keapmock")

def delete_file_deleted_default() -> Case[FileDeletion]:
    return Case.branch_result(DELETED, FileDeletion(file_id='701', deleted=True))

setattr(delete_file_deleted_default, '__module__', "dex_connectors.keap.keapmock")


class Mock:

    def __init__(self, connection_name: str = "keap") -> None:
        self.get_contact_script: Query[GetContactInput, ContactProfile] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.upsert_contact_script: Mutation[UpsertContactInput, ContactProfile] = Mutation(UPSERT_CONTACT_DEFINITION)
        self.upsert_contact_script.default(upsert_contact_upserted_default())
        self.delete_contact_script: Mutation[GetContactInput, ContactDeletion] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self.get_company_script: Query[CompanyIDInput, CompanyProfile] = Query(GET_COMPANY_DEFINITION)
        self.get_company_script.default(get_company_found_default())
        self.list_companies_script: Query[ListCompaniesInput, CompaniesPage] = Query(LIST_COMPANIES_DEFINITION)
        self.list_companies_script.default(list_companies_listed_default())
        self.create_company_script: Mutation[CompanyNameInput, CompanyProfile] = Mutation(CREATE_COMPANY_DEFINITION)
        self.create_company_script.default(create_company_created_default())
        self.update_company_script: Mutation[UpdateCompanyInput, CompanyProfile] = Mutation(UPDATE_COMPANY_DEFINITION)
        self.update_company_script.default(update_company_updated_default())
        self.delete_company_script: Mutation[CompanyIDInput, CompanyDeletion] = Mutation(DELETE_COMPANY_DEFINITION)
        self.delete_company_script.default(delete_company_deleted_default())
        self.get_contact_note_script: Query[ContactNoteIDInput, ContactNote] = Query(GET_CONTACT_NOTE_DEFINITION)
        self.get_contact_note_script.default(get_contact_note_found_default())
        self.list_contact_notes_script: Query[ListContactNotesInput, ContactNotesPage] = Query(LIST_CONTACT_NOTES_DEFINITION)
        self.list_contact_notes_script.default(list_contact_notes_listed_default())
        self.create_contact_note_script: Mutation[CreateContactNoteInput, ContactNote] = Mutation(CREATE_CONTACT_NOTE_DEFINITION)
        self.create_contact_note_script.default(create_contact_note_created_default())
        self.update_contact_note_script: Mutation[UpdateContactNoteInput, ContactNote] = Mutation(UPDATE_CONTACT_NOTE_DEFINITION)
        self.update_contact_note_script.default(update_contact_note_updated_default())
        self.delete_contact_note_script: Mutation[ContactNoteIDInput, ContactNoteDeletion] = Mutation(DELETE_CONTACT_NOTE_DEFINITION)
        self.delete_contact_note_script.default(delete_contact_note_deleted_default())
        self.list_contact_tags_script: Query[ListContactTagsInput, ContactTagsPage] = Query(LIST_CONTACT_TAGS_DEFINITION)
        self.list_contact_tags_script.default(list_contact_tags_listed_default())
        self.apply_contact_tag_script: Mutation[ContactTagInput, ContactTagChange] = Mutation(APPLY_CONTACT_TAG_DEFINITION)
        self.apply_contact_tag_script.default(apply_contact_tag_applied_default())
        self.remove_contact_tag_script: Mutation[ContactTagInput, ContactTagChange] = Mutation(REMOVE_CONTACT_TAG_DEFINITION)
        self.remove_contact_tag_script.default(remove_contact_tag_removed_default())
        self.get_order_script: Query[OrderIDInput, OrderProfile] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_found_default())
        self.list_orders_script: Query[ListOrdersInput, OrdersPage] = Query(LIST_ORDERS_DEFINITION)
        self.list_orders_script.default(list_orders_listed_default())
        self.create_order_script: Mutation[CreateOrderInput, OrderProfile] = Mutation(CREATE_ORDER_DEFINITION)
        self.create_order_script.default(create_order_created_default())
        self.update_order_title_script: Mutation[UpdateOrderTitleInput, OrderProfile] = Mutation(UPDATE_ORDER_TITLE_DEFINITION)
        self.update_order_title_script.default(update_order_title_updated_default())
        self.delete_order_script: Mutation[OrderIDInput, OrderDeletion] = Mutation(DELETE_ORDER_DEFINITION)
        self.delete_order_script.default(delete_order_deleted_default())
        self.get_product_script: Query[ProductIDInput, ProductProfile] = Query(GET_PRODUCT_DEFINITION)
        self.get_product_script.default(get_product_found_default())
        self.list_products_script: Query[ListProductsInput, ProductsPage] = Query(LIST_PRODUCTS_DEFINITION)
        self.list_products_script.default(list_products_listed_default())
        self.create_product_script: Mutation[CreateProductInput, ProductProfile] = Mutation(CREATE_PRODUCT_DEFINITION)
        self.create_product_script.default(create_product_created_default())
        self.update_product_script: Mutation[UpdateProductInput, ProductProfile] = Mutation(UPDATE_PRODUCT_DEFINITION)
        self.update_product_script.default(update_product_updated_default())
        self.delete_product_script: Mutation[ProductIDInput, ProductDeletion] = Mutation(DELETE_PRODUCT_DEFINITION)
        self.delete_product_script.default(delete_product_deleted_default())
        self.list_emails_script: Query[ListEmailsInput, EmailsPage] = Query(LIST_EMAILS_DEFINITION)
        self.list_emails_script.default(list_emails_listed_default())
        self.create_email_record_script: Mutation[CreateEmailRecordInput, EmailRecord] = Mutation(CREATE_EMAIL_RECORD_DEFINITION)
        self.create_email_record_script.default(create_email_record_created_default())
        self.send_email_script: Mutation[SendEmailInput, EmailSendReceipt] = Mutation(SEND_EMAIL_DEFINITION)
        self.send_email_script.default(send_email_sent_default())
        self.delete_email_record_script: Mutation[EmailRecordIDInput, EmailRecordDeletion] = Mutation(DELETE_EMAIL_RECORD_DEFINITION)
        self.delete_email_record_script.default(delete_email_record_deleted_default())
        self.list_files_script: Query[ListFilesInput, FilesPage] = Query(LIST_FILES_DEFINITION)
        self.list_files_script.default(list_files_listed_default())
        self.delete_file_script: Mutation[FileIDInput, FileDeletion] = Mutation(DELETE_FILE_DEFINITION)
        self.delete_file_script.default(delete_file_deleted_default())
        self._connection = new_connection_with_operations(
            get_contact=self.get_contact_script,
            list_contacts=self.list_contacts_script,
            upsert_contact=self.upsert_contact_script,
            delete_contact=self.delete_contact_script,
            get_company=self.get_company_script,
            list_companies=self.list_companies_script,
            create_company=self.create_company_script,
            update_company=self.update_company_script,
            delete_company=self.delete_company_script,
            get_contact_note=self.get_contact_note_script,
            list_contact_notes=self.list_contact_notes_script,
            create_contact_note=self.create_contact_note_script,
            update_contact_note=self.update_contact_note_script,
            delete_contact_note=self.delete_contact_note_script,
            list_contact_tags=self.list_contact_tags_script,
            apply_contact_tag=self.apply_contact_tag_script,
            remove_contact_tag=self.remove_contact_tag_script,
            get_order=self.get_order_script,
            list_orders=self.list_orders_script,
            create_order=self.create_order_script,
            update_order_title=self.update_order_title_script,
            delete_order=self.delete_order_script,
            get_product=self.get_product_script,
            list_products=self.list_products_script,
            create_product=self.create_product_script,
            update_product=self.update_product_script,
            delete_product=self.delete_product_script,
            list_emails=self.list_emails_script,
            create_email_record=self.create_email_record_script,
            send_email=self.send_email_script,
            delete_email_record=self.delete_email_record_script,
            list_files=self.list_files_script,
            delete_file=self.delete_file_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.keap.keapmock")

__all__ = [
    "Mock",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_default",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_listed_default",
    "upsert_contact_upserted",
    "upsert_contact_provider_rejected",
    "upsert_contact_invalid_response",
    "upsert_contact_defect",
    "upsert_contact_retry",
    "upsert_contact_upserted_default",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_invalid_response",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
    "get_company_found",
    "get_company_not_found",
    "get_company_provider_rejected",
    "get_company_invalid_response",
    "get_company_defect",
    "get_company_retry",
    "get_company_found_default",
    "list_companies_listed",
    "list_companies_provider_rejected",
    "list_companies_invalid_response",
    "list_companies_defect",
    "list_companies_retry",
    "list_companies_listed_default",
    "create_company_created",
    "create_company_provider_rejected",
    "create_company_uncertain",
    "create_company_defect",
    "create_company_retry",
    "create_company_created_default",
    "update_company_updated",
    "update_company_not_found",
    "update_company_provider_rejected",
    "update_company_invalid_response",
    "update_company_defect",
    "update_company_retry",
    "update_company_updated_default",
    "delete_company_deleted",
    "delete_company_not_found",
    "delete_company_provider_rejected",
    "delete_company_invalid_response",
    "delete_company_defect",
    "delete_company_retry",
    "delete_company_deleted_default",
    "get_contact_note_found",
    "get_contact_note_not_found",
    "get_contact_note_provider_rejected",
    "get_contact_note_invalid_response",
    "get_contact_note_defect",
    "get_contact_note_retry",
    "get_contact_note_found_default",
    "list_contact_notes_listed",
    "list_contact_notes_not_found",
    "list_contact_notes_provider_rejected",
    "list_contact_notes_invalid_response",
    "list_contact_notes_defect",
    "list_contact_notes_retry",
    "list_contact_notes_listed_default",
    "create_contact_note_created",
    "create_contact_note_provider_rejected",
    "create_contact_note_uncertain",
    "create_contact_note_defect",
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
    "delete_contact_note_invalid_response",
    "delete_contact_note_defect",
    "delete_contact_note_retry",
    "delete_contact_note_deleted_default",
    "list_contact_tags_listed",
    "list_contact_tags_not_found",
    "list_contact_tags_provider_rejected",
    "list_contact_tags_invalid_response",
    "list_contact_tags_defect",
    "list_contact_tags_retry",
    "list_contact_tags_listed_default",
    "apply_contact_tag_applied",
    "apply_contact_tag_not_found",
    "apply_contact_tag_provider_rejected",
    "apply_contact_tag_invalid_response",
    "apply_contact_tag_defect",
    "apply_contact_tag_retry",
    "apply_contact_tag_applied_default",
    "remove_contact_tag_removed",
    "remove_contact_tag_not_found",
    "remove_contact_tag_provider_rejected",
    "remove_contact_tag_invalid_response",
    "remove_contact_tag_defect",
    "remove_contact_tag_retry",
    "remove_contact_tag_removed_default",
    "get_order_found",
    "get_order_not_found",
    "get_order_provider_rejected",
    "get_order_invalid_response",
    "get_order_defect",
    "get_order_retry",
    "get_order_found_default",
    "list_orders_listed",
    "list_orders_provider_rejected",
    "list_orders_invalid_response",
    "list_orders_defect",
    "list_orders_retry",
    "list_orders_listed_default",
    "create_order_created",
    "create_order_provider_rejected",
    "create_order_uncertain",
    "create_order_defect",
    "create_order_retry",
    "create_order_created_default",
    "update_order_title_updated",
    "update_order_title_not_found",
    "update_order_title_provider_rejected",
    "update_order_title_invalid_response",
    "update_order_title_defect",
    "update_order_title_retry",
    "update_order_title_updated_default",
    "delete_order_deleted",
    "delete_order_not_found",
    "delete_order_provider_rejected",
    "delete_order_invalid_response",
    "delete_order_defect",
    "delete_order_retry",
    "delete_order_deleted_default",
    "get_product_found",
    "get_product_not_found",
    "get_product_provider_rejected",
    "get_product_invalid_response",
    "get_product_defect",
    "get_product_retry",
    "get_product_found_default",
    "list_products_listed",
    "list_products_provider_rejected",
    "list_products_invalid_response",
    "list_products_defect",
    "list_products_retry",
    "list_products_listed_default",
    "create_product_created",
    "create_product_provider_rejected",
    "create_product_uncertain",
    "create_product_defect",
    "create_product_retry",
    "create_product_created_default",
    "update_product_updated",
    "update_product_not_found",
    "update_product_provider_rejected",
    "update_product_invalid_response",
    "update_product_defect",
    "update_product_retry",
    "update_product_updated_default",
    "delete_product_deleted",
    "delete_product_not_found",
    "delete_product_provider_rejected",
    "delete_product_invalid_response",
    "delete_product_defect",
    "delete_product_retry",
    "delete_product_deleted_default",
    "list_emails_listed",
    "list_emails_provider_rejected",
    "list_emails_invalid_response",
    "list_emails_defect",
    "list_emails_retry",
    "list_emails_listed_default",
    "create_email_record_created",
    "create_email_record_provider_rejected",
    "create_email_record_uncertain",
    "create_email_record_defect",
    "create_email_record_retry",
    "create_email_record_created_default",
    "send_email_sent",
    "send_email_provider_rejected",
    "send_email_uncertain",
    "send_email_defect",
    "send_email_retry",
    "send_email_sent_default",
    "delete_email_record_deleted",
    "delete_email_record_not_found",
    "delete_email_record_provider_rejected",
    "delete_email_record_invalid_response",
    "delete_email_record_defect",
    "delete_email_record_retry",
    "delete_email_record_deleted_default",
    "list_files_listed",
    "list_files_provider_rejected",
    "list_files_invalid_response",
    "list_files_defect",
    "list_files_retry",
    "list_files_listed_default",
    "delete_file_deleted",
    "delete_file_not_found",
    "delete_file_provider_rejected",
    "delete_file_invalid_response",
    "delete_file_defect",
    "delete_file_retry",
    "delete_file_deleted_default",
]
