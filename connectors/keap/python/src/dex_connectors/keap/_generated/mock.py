# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CompaniesPage, CompanyIDInput, CompanyProfile, ContactNote, ContactNoteIDInput, ContactNotesPage, ContactProfile, ContactTag, ContactTagsPage, ContactsPage, EmailRecord, EmailsPage, FileMetadata, FilesPage, GetContactInput, ListCompaniesInput, ListContactNotesInput, ListContactTagsInput, ListContactsInput, ListEmailsInput, ListFilesInput, ListOrdersInput, ListProductsInput, OrderIDInput, OrderProfile, OrdersPage, ProductIDInput, ProductProfile, ProductsPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_COMPANY_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_NOTE_DEFINITION, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COMPANIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_NOTES_DEFINITION, LIST_CONTACT_TAGS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_FILES_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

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


class Mock:

    def __init__(self, connection_name: str = "keap") -> None:
        self.get_contact_script: Query[GetContactInput, ContactProfile] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.get_company_script: Query[CompanyIDInput, CompanyProfile] = Query(GET_COMPANY_DEFINITION)
        self.get_company_script.default(get_company_found_default())
        self.list_companies_script: Query[ListCompaniesInput, CompaniesPage] = Query(LIST_COMPANIES_DEFINITION)
        self.list_companies_script.default(list_companies_listed_default())
        self.get_contact_note_script: Query[ContactNoteIDInput, ContactNote] = Query(GET_CONTACT_NOTE_DEFINITION)
        self.get_contact_note_script.default(get_contact_note_found_default())
        self.list_contact_notes_script: Query[ListContactNotesInput, ContactNotesPage] = Query(LIST_CONTACT_NOTES_DEFINITION)
        self.list_contact_notes_script.default(list_contact_notes_listed_default())
        self.list_contact_tags_script: Query[ListContactTagsInput, ContactTagsPage] = Query(LIST_CONTACT_TAGS_DEFINITION)
        self.list_contact_tags_script.default(list_contact_tags_listed_default())
        self.get_order_script: Query[OrderIDInput, OrderProfile] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_found_default())
        self.list_orders_script: Query[ListOrdersInput, OrdersPage] = Query(LIST_ORDERS_DEFINITION)
        self.list_orders_script.default(list_orders_listed_default())
        self.get_product_script: Query[ProductIDInput, ProductProfile] = Query(GET_PRODUCT_DEFINITION)
        self.get_product_script.default(get_product_found_default())
        self.list_products_script: Query[ListProductsInput, ProductsPage] = Query(LIST_PRODUCTS_DEFINITION)
        self.list_products_script.default(list_products_listed_default())
        self.list_emails_script: Query[ListEmailsInput, EmailsPage] = Query(LIST_EMAILS_DEFINITION)
        self.list_emails_script.default(list_emails_listed_default())
        self.list_files_script: Query[ListFilesInput, FilesPage] = Query(LIST_FILES_DEFINITION)
        self.list_files_script.default(list_files_listed_default())
        self._connection = new_connection_with_operations(
            get_contact=self.get_contact_script,
            list_contacts=self.list_contacts_script,
            get_company=self.get_company_script,
            list_companies=self.list_companies_script,
            get_contact_note=self.get_contact_note_script,
            list_contact_notes=self.list_contact_notes_script,
            list_contact_tags=self.list_contact_tags_script,
            get_order=self.get_order_script,
            list_orders=self.list_orders_script,
            get_product=self.get_product_script,
            list_products=self.list_products_script,
            list_emails=self.list_emails_script,
            list_files=self.list_files_script,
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
    "list_contact_tags_listed",
    "list_contact_tags_not_found",
    "list_contact_tags_provider_rejected",
    "list_contact_tags_invalid_response",
    "list_contact_tags_defect",
    "list_contact_tags_retry",
    "list_contact_tags_listed_default",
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
    "list_emails_listed",
    "list_emails_provider_rejected",
    "list_emails_invalid_response",
    "list_emails_defect",
    "list_emails_retry",
    "list_emails_listed_default",
    "list_files_listed",
    "list_files_provider_rejected",
    "list_files_invalid_response",
    "list_files_defect",
    "list_files_retry",
    "list_files_listed_default",
]
