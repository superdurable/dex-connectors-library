# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AppointmentMetadata, AppointmentPage, CRMRecordMetadata, CRMRecordsPage, CRMViewMetadata, CRMViews, ContactMetadata, ContactViewMetadata, ContactViews, ContactsPage, DeleteAccountInput, DeleteAppointmentInput, DeleteContactInput, DeleteDealInput, DeleteNoteInput, DeleteSalesActivityInput, DeletedCRMRecord, DeletedContact, GetAccountInput, GetAppointmentInput, GetContactInput, GetDealInput, GetSalesActivityInput, ListAccountViewsInput, ListAccountsInput, ListAppointmentsInput, ListContactViewsInput, ListContactsInput, ListDealViewsInput, ListDealsInput, ListSalesActivitiesInput, NoteMetadata, SalesActivityMetadata, SalesActivityPage, UpdateAccountInput, UpdateAppointmentInput, UpdateContactInput, UpdateDealInput, UpdateNoteInput, UpdateSalesActivityInput
from .definitions import CONNECTOR_ID, DEFECT, DELETED, DELETE_ACCOUNT_DEFINITION, DELETE_APPOINTMENT_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_DEAL_DEFINITION, DELETE_NOTE_DEFINITION, DELETE_SALES_ACTIVITY_DEFINITION, FOUND, GET_ACCOUNT_DEFINITION, GET_APPOINTMENT_DEFINITION, GET_CONTACT_DEFINITION, GET_DEAL_DEFINITION, GET_SALES_ACTIVITY_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_ACCOUNT_VIEWS_DEFINITION, LIST_APPOINTMENTS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_VIEWS_DEFINITION, LIST_DEALS_DEFINITION, LIST_DEAL_VIEWS_DEFINITION, LIST_SALES_ACTIVITIES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UPDATED, UPDATE_ACCOUNT_DEFINITION, UPDATE_APPOINTMENT_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_DEAL_DEFINITION, UPDATE_NOTE_DEFINITION, UPDATE_SALES_ACTIVITY_DEFINITION

def list_contact_views_listed(value: ContactViews, failure: Failure | None = None) -> Case[ContactViews]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_views_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contact_views_provider_rejected(value: ContactViews, failure: Failure | None = None) -> Case[ContactViews]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_views_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contact_views_invalid_response(value: ContactViews, failure: Failure | None = None) -> Case[ContactViews]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_views_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contact_views_defect(value: ContactViews, failure: Failure | None = None) -> Case[ContactViews]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_views_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contact_views_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactViews]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_views_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contact_views_listed_default() -> Case[ContactViews]:
    return Case.branch_result(LISTED, ContactViews(views=(ContactViewMetadata(id=1, name='All Contacts'),)))

setattr(list_contact_views_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_contact_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_contact_found_default() -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, ContactMetadata(id=144, first_name='Ada', last_name='Lovelace', email_address='ada@example.com'))

setattr(get_contact_found_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contacts_not_found(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_contacts_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(ContactMetadata(id=144, first_name='Ada', last_name='Lovelace', email_address='ada@example.com'),), page=1, total=1))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_contact_updated(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_contact_updated_default() -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, ContactMetadata(id=144, first_name='Ada', last_name='Byron', email_address='ada@example.com'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_contact_deleted(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_contact_provider_rejected(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_contact_defect(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContact]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_contact_deleted_default() -> Case[DeletedContact]:
    return Case.branch_result(DELETED, DeletedContact(contact_id='144', deleted=True))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_account_views_listed(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_account_views_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_account_views_provider_rejected(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_account_views_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_account_views_invalid_response(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_account_views_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_account_views_defect(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_account_views_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_account_views_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMViews]:
    return Case.retry(failure, after_seconds)

setattr(list_account_views_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_account_views_listed_default() -> Case[CRMViews]:
    return Case.branch_result(LISTED, CRMViews(views=(CRMViewMetadata(id=1, name='All Accounts'),)))

setattr(list_account_views_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_account_found(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_account_not_found(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_account_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_account_provider_rejected(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_account_invalid_response(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_account_defect(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_account_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMRecordMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_account_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_account_found_default() -> Case[CRMRecordMetadata]:
    return Case.branch_result(FOUND, CRMRecordMetadata(id=301, name='Acme'))

setattr(get_account_found_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_accounts_listed(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_accounts_not_found(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_accounts_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_accounts_provider_rejected(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_accounts_invalid_response(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_accounts_defect(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMRecordsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_accounts_listed_default() -> Case[CRMRecordsPage]:
    return Case.branch_result(LISTED, CRMRecordsPage(records=(CRMRecordMetadata(id=301, name='Acme'),), page=1, total=1))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_account_updated(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_account_updated, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_account_not_found(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_account_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_account_provider_rejected(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_account_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_account_invalid_response(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_account_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_account_defect(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_account_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_account_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMRecordMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_account_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_account_updated_default() -> Case[CRMRecordMetadata]:
    return Case.branch_result(UPDATED, CRMRecordMetadata(id=301, name='Acme Updated'))

setattr(update_account_updated_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_account_deleted(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_account_deleted, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_account_provider_rejected(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_account_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_account_defect(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_account_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_account_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCRMRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_account_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_account_deleted_default() -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, DeletedCRMRecord(id=301, deleted=True))

setattr(delete_account_deleted_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deal_views_listed(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_deal_views_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deal_views_provider_rejected(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_deal_views_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deal_views_invalid_response(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_deal_views_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deal_views_defect(value: CRMViews, failure: Failure | None = None) -> Case[CRMViews]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_deal_views_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deal_views_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMViews]:
    return Case.retry(failure, after_seconds)

setattr(list_deal_views_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deal_views_listed_default() -> Case[CRMViews]:
    return Case.branch_result(LISTED, CRMViews(views=(CRMViewMetadata(id=1, name='All Deals'),)))

setattr(list_deal_views_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_deal_found(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_deal_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_deal_not_found(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_deal_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_deal_provider_rejected(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_deal_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_deal_invalid_response(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_deal_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_deal_defect(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_deal_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_deal_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMRecordMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_deal_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_deal_found_default() -> Case[CRMRecordMetadata]:
    return Case.branch_result(FOUND, CRMRecordMetadata(id=401, name='Expansion Deal'))

setattr(get_deal_found_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deals_listed(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_deals_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deals_not_found(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_deals_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deals_provider_rejected(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_deals_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deals_invalid_response(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_deals_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deals_defect(value: CRMRecordsPage, failure: Failure | None = None) -> Case[CRMRecordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_deals_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deals_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMRecordsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_deals_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_deals_listed_default() -> Case[CRMRecordsPage]:
    return Case.branch_result(LISTED, CRMRecordsPage(records=(CRMRecordMetadata(id=401, name='Expansion Deal'),), page=1, total=1))

setattr(list_deals_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_deal_updated(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_deal_updated, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_deal_not_found(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_deal_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_deal_provider_rejected(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_deal_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_deal_invalid_response(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_deal_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_deal_defect(value: CRMRecordMetadata, failure: Failure | None = None) -> Case[CRMRecordMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_deal_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_deal_retry(failure: Failure, after_seconds: float = 0) -> Case[CRMRecordMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_deal_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_deal_updated_default() -> Case[CRMRecordMetadata]:
    return Case.branch_result(UPDATED, CRMRecordMetadata(id=401, name='Updated Deal'))

setattr(update_deal_updated_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_deal_deleted(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_deal_deleted, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_deal_provider_rejected(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_deal_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_deal_defect(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_deal_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_deal_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCRMRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_deal_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_deal_deleted_default() -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, DeletedCRMRecord(id=401, deleted=True))

setattr(delete_deal_deleted_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_note_updated(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_note_updated, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_note_not_found(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_note_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_note_provider_rejected(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_note_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_note_defect(value: NoteMetadata, failure: Failure | None = None) -> Case[NoteMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_note_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_note_retry(failure: Failure, after_seconds: float = 0) -> Case[NoteMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_note_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_note_updated_default() -> Case[NoteMetadata]:
    return Case.branch_result(UPDATED, NoteMetadata(id=501, description='Updated note'))

setattr(update_note_updated_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_note_deleted(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_note_deleted, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_note_provider_rejected(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_note_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_note_defect(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_note_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_note_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCRMRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_note_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_note_deleted_default() -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, DeletedCRMRecord(id=501, deleted=True))

setattr(delete_note_deleted_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_appointment_found(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_appointment_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_appointment_not_found(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_appointment_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_appointment_provider_rejected(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_appointment_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_appointment_invalid_response(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_appointment_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_appointment_defect(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_appointment_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_appointment_retry(failure: Failure, after_seconds: float = 0) -> Case[AppointmentMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_appointment_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_appointment_found_default() -> Case[AppointmentMetadata]:
    return Case.branch_result(FOUND, AppointmentMetadata(id=601, title='Expansion Appointment', from_date='2026-11-20T10:00:00Z', end_date='2026-11-20T11:00:00Z'))

setattr(get_appointment_found_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_appointments_listed(value: AppointmentPage, failure: Failure | None = None) -> Case[AppointmentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_appointments_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_appointments_provider_rejected(value: AppointmentPage, failure: Failure | None = None) -> Case[AppointmentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_appointments_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_appointments_invalid_response(value: AppointmentPage, failure: Failure | None = None) -> Case[AppointmentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_appointments_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_appointments_defect(value: AppointmentPage, failure: Failure | None = None) -> Case[AppointmentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_appointments_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_appointments_retry(failure: Failure, after_seconds: float = 0) -> Case[AppointmentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_appointments_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_appointments_listed_default() -> Case[AppointmentPage]:
    return Case.branch_result(LISTED, AppointmentPage(appointments=(AppointmentMetadata(id=601, title='Expansion Appointment', from_date='2026-11-20T10:00:00Z', end_date='2026-11-20T11:00:00Z'),), total=1))

setattr(list_appointments_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_appointment_updated(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_appointment_updated, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_appointment_not_found(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_appointment_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_appointment_provider_rejected(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_appointment_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_appointment_defect(value: AppointmentMetadata, failure: Failure | None = None) -> Case[AppointmentMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_appointment_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_appointment_retry(failure: Failure, after_seconds: float = 0) -> Case[AppointmentMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_appointment_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_appointment_updated_default() -> Case[AppointmentMetadata]:
    return Case.branch_result(UPDATED, AppointmentMetadata(id=601, title='Expansion Appointment', from_date='2026-11-20T10:00:00Z', end_date='2026-11-20T11:00:00Z'))

setattr(update_appointment_updated_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_appointment_deleted(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_appointment_deleted, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_appointment_provider_rejected(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_appointment_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_appointment_defect(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_appointment_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_appointment_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCRMRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_appointment_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_appointment_deleted_default() -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, DeletedCRMRecord(id=601, deleted=True))

setattr(delete_appointment_deleted_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_sales_activity_found(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_sales_activity_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_sales_activity_not_found(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_sales_activity_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_sales_activity_provider_rejected(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_sales_activity_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_sales_activity_invalid_response(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_sales_activity_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_sales_activity_defect(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_sales_activity_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_sales_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[SalesActivityMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_sales_activity_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def get_sales_activity_found_default() -> Case[SalesActivityMetadata]:
    return Case.branch_result(FOUND, SalesActivityMetadata(id=701, title='Expansion Call', start_date='2026-11-20T10:00:00Z', end_date='2026-11-20T11:00:00Z'))

setattr(get_sales_activity_found_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_sales_activities_listed(value: SalesActivityPage, failure: Failure | None = None) -> Case[SalesActivityPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sales_activities_listed, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_sales_activities_provider_rejected(value: SalesActivityPage, failure: Failure | None = None) -> Case[SalesActivityPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sales_activities_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_sales_activities_invalid_response(value: SalesActivityPage, failure: Failure | None = None) -> Case[SalesActivityPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sales_activities_invalid_response, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_sales_activities_defect(value: SalesActivityPage, failure: Failure | None = None) -> Case[SalesActivityPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sales_activities_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_sales_activities_retry(failure: Failure, after_seconds: float = 0) -> Case[SalesActivityPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sales_activities_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def list_sales_activities_listed_default() -> Case[SalesActivityPage]:
    return Case.branch_result(LISTED, SalesActivityPage(activities=(SalesActivityMetadata(id=701, title='Expansion Call', start_date='2026-11-20T10:00:00Z', end_date='2026-11-20T11:00:00Z'),), total=1))

setattr(list_sales_activities_listed_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_sales_activity_updated(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_sales_activity_updated, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_sales_activity_not_found(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_sales_activity_not_found, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_sales_activity_provider_rejected(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_sales_activity_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_sales_activity_defect(value: SalesActivityMetadata, failure: Failure | None = None) -> Case[SalesActivityMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_sales_activity_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_sales_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[SalesActivityMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_sales_activity_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def update_sales_activity_updated_default() -> Case[SalesActivityMetadata]:
    return Case.branch_result(UPDATED, SalesActivityMetadata(id=701, title='Expansion Call', start_date='2026-11-20T10:00:00Z', end_date='2026-11-20T11:00:00Z'))

setattr(update_sales_activity_updated_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_sales_activity_deleted(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_sales_activity_deleted, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_sales_activity_provider_rejected(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_sales_activity_provider_rejected, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_sales_activity_defect(value: DeletedCRMRecord, failure: Failure | None = None) -> Case[DeletedCRMRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_sales_activity_defect, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_sales_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCRMRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_sales_activity_retry, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

def delete_sales_activity_deleted_default() -> Case[DeletedCRMRecord]:
    return Case.branch_result(DELETED, DeletedCRMRecord(id=701, deleted=True))

setattr(delete_sales_activity_deleted_default, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")


class Mock:

    def __init__(self, connection_name: str = "freshsales") -> None:
        self.list_contact_views_script: Query[ListContactViewsInput, ContactViews] = Query(LIST_CONTACT_VIEWS_DEFINITION)
        self.list_contact_views_script.default(list_contact_views_listed_default())
        self.get_contact_script: Query[GetContactInput, ContactMetadata] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactMetadata] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, DeletedContact] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self.list_account_views_script: Query[ListAccountViewsInput, CRMViews] = Query(LIST_ACCOUNT_VIEWS_DEFINITION)
        self.list_account_views_script.default(list_account_views_listed_default())
        self.get_account_script: Query[GetAccountInput, CRMRecordMetadata] = Query(GET_ACCOUNT_DEFINITION)
        self.get_account_script.default(get_account_found_default())
        self.list_accounts_script: Query[ListAccountsInput, CRMRecordsPage] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.update_account_script: Mutation[UpdateAccountInput, CRMRecordMetadata] = Mutation(UPDATE_ACCOUNT_DEFINITION)
        self.update_account_script.default(update_account_updated_default())
        self.delete_account_script: Mutation[DeleteAccountInput, DeletedCRMRecord] = Mutation(DELETE_ACCOUNT_DEFINITION)
        self.delete_account_script.default(delete_account_deleted_default())
        self.list_deal_views_script: Query[ListDealViewsInput, CRMViews] = Query(LIST_DEAL_VIEWS_DEFINITION)
        self.list_deal_views_script.default(list_deal_views_listed_default())
        self.get_deal_script: Query[GetDealInput, CRMRecordMetadata] = Query(GET_DEAL_DEFINITION)
        self.get_deal_script.default(get_deal_found_default())
        self.list_deals_script: Query[ListDealsInput, CRMRecordsPage] = Query(LIST_DEALS_DEFINITION)
        self.list_deals_script.default(list_deals_listed_default())
        self.update_deal_script: Mutation[UpdateDealInput, CRMRecordMetadata] = Mutation(UPDATE_DEAL_DEFINITION)
        self.update_deal_script.default(update_deal_updated_default())
        self.delete_deal_script: Mutation[DeleteDealInput, DeletedCRMRecord] = Mutation(DELETE_DEAL_DEFINITION)
        self.delete_deal_script.default(delete_deal_deleted_default())
        self.update_note_script: Mutation[UpdateNoteInput, NoteMetadata] = Mutation(UPDATE_NOTE_DEFINITION)
        self.update_note_script.default(update_note_updated_default())
        self.delete_note_script: Mutation[DeleteNoteInput, DeletedCRMRecord] = Mutation(DELETE_NOTE_DEFINITION)
        self.delete_note_script.default(delete_note_deleted_default())
        self.get_appointment_script: Query[GetAppointmentInput, AppointmentMetadata] = Query(GET_APPOINTMENT_DEFINITION)
        self.get_appointment_script.default(get_appointment_found_default())
        self.list_appointments_script: Query[ListAppointmentsInput, AppointmentPage] = Query(LIST_APPOINTMENTS_DEFINITION)
        self.list_appointments_script.default(list_appointments_listed_default())
        self.update_appointment_script: Mutation[UpdateAppointmentInput, AppointmentMetadata] = Mutation(UPDATE_APPOINTMENT_DEFINITION)
        self.update_appointment_script.default(update_appointment_updated_default())
        self.delete_appointment_script: Mutation[DeleteAppointmentInput, DeletedCRMRecord] = Mutation(DELETE_APPOINTMENT_DEFINITION)
        self.delete_appointment_script.default(delete_appointment_deleted_default())
        self.get_sales_activity_script: Query[GetSalesActivityInput, SalesActivityMetadata] = Query(GET_SALES_ACTIVITY_DEFINITION)
        self.get_sales_activity_script.default(get_sales_activity_found_default())
        self.list_sales_activities_script: Query[ListSalesActivitiesInput, SalesActivityPage] = Query(LIST_SALES_ACTIVITIES_DEFINITION)
        self.list_sales_activities_script.default(list_sales_activities_listed_default())
        self.update_sales_activity_script: Mutation[UpdateSalesActivityInput, SalesActivityMetadata] = Mutation(UPDATE_SALES_ACTIVITY_DEFINITION)
        self.update_sales_activity_script.default(update_sales_activity_updated_default())
        self.delete_sales_activity_script: Mutation[DeleteSalesActivityInput, DeletedCRMRecord] = Mutation(DELETE_SALES_ACTIVITY_DEFINITION)
        self.delete_sales_activity_script.default(delete_sales_activity_deleted_default())
        self._connection = new_connection_with_operations(
            list_contact_views=self.list_contact_views_script,
            get_contact=self.get_contact_script,
            list_contacts=self.list_contacts_script,
            update_contact=self.update_contact_script,
            delete_contact=self.delete_contact_script,
            list_account_views=self.list_account_views_script,
            get_account=self.get_account_script,
            list_accounts=self.list_accounts_script,
            update_account=self.update_account_script,
            delete_account=self.delete_account_script,
            list_deal_views=self.list_deal_views_script,
            get_deal=self.get_deal_script,
            list_deals=self.list_deals_script,
            update_deal=self.update_deal_script,
            delete_deal=self.delete_deal_script,
            update_note=self.update_note_script,
            delete_note=self.delete_note_script,
            get_appointment=self.get_appointment_script,
            list_appointments=self.list_appointments_script,
            update_appointment=self.update_appointment_script,
            delete_appointment=self.delete_appointment_script,
            get_sales_activity=self.get_sales_activity_script,
            list_sales_activities=self.list_sales_activities_script,
            update_sales_activity=self.update_sales_activity_script,
            delete_sales_activity=self.delete_sales_activity_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.freshworks_freshsales.freshsalesmock")

__all__ = [
    "Mock",
    "list_contact_views_listed",
    "list_contact_views_provider_rejected",
    "list_contact_views_invalid_response",
    "list_contact_views_defect",
    "list_contact_views_retry",
    "list_contact_views_listed_default",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_default",
    "list_contacts_listed",
    "list_contacts_not_found",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_listed_default",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_invalid_response",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_updated_default",
    "delete_contact_deleted",
    "delete_contact_provider_rejected",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
    "list_account_views_listed",
    "list_account_views_provider_rejected",
    "list_account_views_invalid_response",
    "list_account_views_defect",
    "list_account_views_retry",
    "list_account_views_listed_default",
    "get_account_found",
    "get_account_not_found",
    "get_account_provider_rejected",
    "get_account_invalid_response",
    "get_account_defect",
    "get_account_retry",
    "get_account_found_default",
    "list_accounts_listed",
    "list_accounts_not_found",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "update_account_updated",
    "update_account_not_found",
    "update_account_provider_rejected",
    "update_account_invalid_response",
    "update_account_defect",
    "update_account_retry",
    "update_account_updated_default",
    "delete_account_deleted",
    "delete_account_provider_rejected",
    "delete_account_defect",
    "delete_account_retry",
    "delete_account_deleted_default",
    "list_deal_views_listed",
    "list_deal_views_provider_rejected",
    "list_deal_views_invalid_response",
    "list_deal_views_defect",
    "list_deal_views_retry",
    "list_deal_views_listed_default",
    "get_deal_found",
    "get_deal_not_found",
    "get_deal_provider_rejected",
    "get_deal_invalid_response",
    "get_deal_defect",
    "get_deal_retry",
    "get_deal_found_default",
    "list_deals_listed",
    "list_deals_not_found",
    "list_deals_provider_rejected",
    "list_deals_invalid_response",
    "list_deals_defect",
    "list_deals_retry",
    "list_deals_listed_default",
    "update_deal_updated",
    "update_deal_not_found",
    "update_deal_provider_rejected",
    "update_deal_invalid_response",
    "update_deal_defect",
    "update_deal_retry",
    "update_deal_updated_default",
    "delete_deal_deleted",
    "delete_deal_provider_rejected",
    "delete_deal_defect",
    "delete_deal_retry",
    "delete_deal_deleted_default",
    "update_note_updated",
    "update_note_not_found",
    "update_note_provider_rejected",
    "update_note_defect",
    "update_note_retry",
    "update_note_updated_default",
    "delete_note_deleted",
    "delete_note_provider_rejected",
    "delete_note_defect",
    "delete_note_retry",
    "delete_note_deleted_default",
    "get_appointment_found",
    "get_appointment_not_found",
    "get_appointment_provider_rejected",
    "get_appointment_invalid_response",
    "get_appointment_defect",
    "get_appointment_retry",
    "get_appointment_found_default",
    "list_appointments_listed",
    "list_appointments_provider_rejected",
    "list_appointments_invalid_response",
    "list_appointments_defect",
    "list_appointments_retry",
    "list_appointments_listed_default",
    "update_appointment_updated",
    "update_appointment_not_found",
    "update_appointment_provider_rejected",
    "update_appointment_defect",
    "update_appointment_retry",
    "update_appointment_updated_default",
    "delete_appointment_deleted",
    "delete_appointment_provider_rejected",
    "delete_appointment_defect",
    "delete_appointment_retry",
    "delete_appointment_deleted_default",
    "get_sales_activity_found",
    "get_sales_activity_not_found",
    "get_sales_activity_provider_rejected",
    "get_sales_activity_invalid_response",
    "get_sales_activity_defect",
    "get_sales_activity_retry",
    "get_sales_activity_found_default",
    "list_sales_activities_listed",
    "list_sales_activities_provider_rejected",
    "list_sales_activities_invalid_response",
    "list_sales_activities_defect",
    "list_sales_activities_retry",
    "list_sales_activities_listed_default",
    "update_sales_activity_updated",
    "update_sales_activity_not_found",
    "update_sales_activity_provider_rejected",
    "update_sales_activity_defect",
    "update_sales_activity_retry",
    "update_sales_activity_updated_default",
    "delete_sales_activity_deleted",
    "delete_sales_activity_provider_rejected",
    "delete_sales_activity_defect",
    "delete_sales_activity_retry",
    "delete_sales_activity_deleted_default",
]
