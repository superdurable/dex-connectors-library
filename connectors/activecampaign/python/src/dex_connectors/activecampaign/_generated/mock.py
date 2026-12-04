# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccountContactAssociation, AccountContactDeletion, AccountContactsPage, AccountDeletion, AccountMetadata, AccountsPage, ApplyTagToContactInput, ConnectionDeletion, ConnectionMetadata, ConnectionsPage, ContactListMembership, ContactListMembershipsPage, ContactMetadata, ContactTagAssociation, ContactTagAssociations, ContactTagRemoval, ContactsPage, CreateAccountContactInput, CreateAccountInput, CreateConnectionInput, CreateDealInput, CreateDealNoteInput, CreateEcommerceCustomerInput, CreateTagInput, DealDeletion, DealMetadata, DealNoteMetadata, DealNotesPage, DealsPage, DeleteAccountContactInput, DeleteAccountInput, DeleteConnectionInput, DeleteDealInput, DeleteEcommerceCustomerInput, DeleteTagInput, EcommerceCustomerDeletion, EcommerceCustomerMetadata, EcommerceCustomersPage, EcommerceOrderLineItemInput, EcommerceOrderMetadata, EcommerceOrderProductMetadata, EcommerceOrderProductsPage, EcommerceOrderUpsertMetadata, EcommerceOrdersPage, GetAccountContactInput, GetAccountInput, GetConnectionInput, GetContactInput, GetDealInput, GetDealNoteInput, GetEcommerceCustomerInput, GetEcommerceOrderInput, GetEcommerceOrderProductInput, GetListInput, GetTagInput, ListAccountContactsInput, ListAccountsInput, ListConnectionsInput, ListContactListMembershipsInput, ListContactTagsInput, ListContactsInput, ListDealNotesInput, ListDealsInput, ListEcommerceCustomersInput, ListEcommerceOrderProductsInput, ListEcommerceOrdersInput, ListListsInput, ListMetadata, ListProductsForEcommerceOrderInput, ListTagsInput, ListsPage, RemoveTagFromContactInput, SetContactListMembershipInput, SyncContactInput, TagDeletion, TagMetadata, TagsPage, UpdateAccountContactInput, UpdateAccountInput, UpdateConnectionInput, UpdateContactInput, UpdateDealInput, UpdateDealNoteInput, UpdateEcommerceCustomerInput, UpdateTagInput, UpsertEcommerceOrderInput
from .definitions import CONNECTOR_ID, APPLIED, APPLY_TAG_TO_CONTACT_DEFINITION, CREATED, CREATE_ACCOUNT_CONTACT_DEFINITION, CREATE_ACCOUNT_DEFINITION, CREATE_CONNECTION_DEFINITION, CREATE_DEAL_DEFINITION, CREATE_DEAL_NOTE_DEFINITION, CREATE_ECOMMERCE_CUSTOMER_DEFINITION, CREATE_TAG_DEFINITION, DEFECT, DELETED, DELETE_ACCOUNT_CONTACT_DEFINITION, DELETE_ACCOUNT_DEFINITION, DELETE_CONNECTION_DEFINITION, DELETE_DEAL_DEFINITION, DELETE_ECOMMERCE_CUSTOMER_DEFINITION, DELETE_TAG_DEFINITION, FOUND, GET_ACCOUNT_CONTACT_DEFINITION, GET_ACCOUNT_DEFINITION, GET_CONNECTION_DEFINITION, GET_CONTACT_DEFINITION, GET_DEAL_DEFINITION, GET_DEAL_NOTE_DEFINITION, GET_ECOMMERCE_CUSTOMER_DEFINITION, GET_ECOMMERCE_ORDER_DEFINITION, GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION, GET_LIST_DEFINITION, GET_TAG_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_ACCOUNT_CONTACTS_DEFINITION, LIST_CONNECTIONS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION, LIST_CONTACT_TAGS_DEFINITION, LIST_DEALS_DEFINITION, LIST_DEAL_NOTES_DEFINITION, LIST_ECOMMERCE_CUSTOMERS_DEFINITION, LIST_ECOMMERCE_ORDERS_DEFINITION, LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION, LIST_LISTS_DEFINITION, LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION, LIST_TAGS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_TAG_FROM_CONTACT_DEFINITION, SUBSCRIBED, SUBSCRIBE_CONTACT_TO_LIST_DEFINITION, SYNCED, SYNC_CONTACT_DEFINITION, UNCERTAIN, UNSUBSCRIBED, UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION, UPDATED, UPDATE_ACCOUNT_CONTACT_DEFINITION, UPDATE_ACCOUNT_DEFINITION, UPDATE_CONNECTION_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_DEAL_DEFINITION, UPDATE_DEAL_NOTE_DEFINITION, UPDATE_ECOMMERCE_CUSTOMER_DEFINITION, UPDATE_TAG_DEFINITION, UPSERTED, UPSERT_ECOMMERCE_ORDER_DEFINITION

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(ContactMetadata(id='68', email='ada@example.com', first_name='Ada', last_name='Lovelace'),), offset=0, limit=20, total=1))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_contact_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_contact_found_default() -> Case[ContactMetadata]:
    return Case.branch_result(FOUND, ContactMetadata(id='68', email='ada@example.com', first_name='Ada', last_name='Lovelace'))

setattr(get_contact_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_accounts_listed(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_accounts_provider_rejected(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_accounts_invalid_response(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_accounts_defect(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_accounts_listed_default() -> Case[AccountsPage]:
    return Case.branch_result(LISTED, AccountsPage(accounts=(AccountMetadata(id='1', name='Example Account', account_url='https://example.com'),), offset=0, limit=20, total=1))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_found(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_not_found(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_account_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_provider_rejected(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_invalid_response(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_defect(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_account_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_found_default() -> Case[AccountMetadata]:
    return Case.branch_result(FOUND, AccountMetadata(id='1', name='Example Account', account_url='https://example.com'))

setattr(get_account_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_tags_listed(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tags_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_tags_provider_rejected(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tags_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_tags_invalid_response(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tags_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_tags_defect(value: TagsPage, failure: Failure | None = None) -> Case[TagsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tags_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_tags_retry(failure: Failure, after_seconds: float = 0) -> Case[TagsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tags_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_tags_listed_default() -> Case[TagsPage]:
    return Case.branch_result(LISTED, TagsPage(tags=(TagMetadata(id='16', name='Newsletter', description='Monthly', tag_type='contact'),), offset=0, limit=20, total=1))

setattr(list_tags_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_tag_found(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_tag_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_tag_not_found(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_tag_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_tag_provider_rejected(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_tag_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_tag_invalid_response(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_tag_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_tag_defect(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_tag_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[TagMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_tag_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_tag_found_default() -> Case[TagMetadata]:
    return Case.branch_result(FOUND, TagMetadata(id='16', name='Newsletter', description='Monthly', tag_type='contact'))

setattr(get_tag_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_lists_listed(value: ListsPage, failure: Failure | None = None) -> Case[ListsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_lists_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_lists_provider_rejected(value: ListsPage, failure: Failure | None = None) -> Case[ListsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_lists_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_lists_invalid_response(value: ListsPage, failure: Failure | None = None) -> Case[ListsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_lists_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_lists_defect(value: ListsPage, failure: Failure | None = None) -> Case[ListsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_lists_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_lists_retry(failure: Failure, after_seconds: float = 0) -> Case[ListsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_lists_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_lists_listed_default() -> Case[ListsPage]:
    return Case.branch_result(LISTED, ListsPage(lists=(ListMetadata(id='11', name='Newsletter', active_subscribers=7, non_deleted_subscribers=8),), offset=0, limit=20, total=1))

setattr(list_lists_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_list_found(value: ListMetadata, failure: Failure | None = None) -> Case[ListMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_list_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_list_not_found(value: ListMetadata, failure: Failure | None = None) -> Case[ListMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_list_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_list_provider_rejected(value: ListMetadata, failure: Failure | None = None) -> Case[ListMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_list_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_list_invalid_response(value: ListMetadata, failure: Failure | None = None) -> Case[ListMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_list_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_list_defect(value: ListMetadata, failure: Failure | None = None) -> Case[ListMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_list_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ListMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_list_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_list_found_default() -> Case[ListMetadata]:
    return Case.branch_result(FOUND, ListMetadata(id='11', name='Newsletter', active_subscribers=0, non_deleted_subscribers=0))

setattr(get_list_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deal_notes_listed(value: DealNotesPage, failure: Failure | None = None) -> Case[DealNotesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_deal_notes_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deal_notes_provider_rejected(value: DealNotesPage, failure: Failure | None = None) -> Case[DealNotesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_deal_notes_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deal_notes_invalid_response(value: DealNotesPage, failure: Failure | None = None) -> Case[DealNotesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_deal_notes_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deal_notes_defect(value: DealNotesPage, failure: Failure | None = None) -> Case[DealNotesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_deal_notes_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deal_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[DealNotesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_deal_notes_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deal_notes_listed_default() -> Case[DealNotesPage]:
    return Case.branch_result(LISTED, DealNotesPage(notes=(DealNoteMetadata(id='91', deal_id='46', text='Follow up'),), offset=0, limit=20, total=1))

setattr(list_deal_notes_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_note_found(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_deal_note_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_note_not_found(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_deal_note_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_note_provider_rejected(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_deal_note_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_note_invalid_response(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_deal_note_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_note_defect(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_deal_note_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_note_retry(failure: Failure, after_seconds: float = 0) -> Case[DealNoteMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_deal_note_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_note_found_default() -> Case[DealNoteMetadata]:
    return Case.branch_result(FOUND, DealNoteMetadata(id='91', deal_id='46', text='Follow up'))

setattr(get_deal_note_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_account_contacts_listed(value: AccountContactsPage, failure: Failure | None = None) -> Case[AccountContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_account_contacts_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_account_contacts_provider_rejected(value: AccountContactsPage, failure: Failure | None = None) -> Case[AccountContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_account_contacts_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_account_contacts_invalid_response(value: AccountContactsPage, failure: Failure | None = None) -> Case[AccountContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_account_contacts_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_account_contacts_defect(value: AccountContactsPage, failure: Failure | None = None) -> Case[AccountContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_account_contacts_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_account_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_account_contacts_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_account_contacts_listed_default() -> Case[AccountContactsPage]:
    return Case.branch_result(LISTED, AccountContactsPage(associations=(AccountContactAssociation(id='17', account_id='2', contact_id='3', job_title='Manager'),), offset=0, limit=20, total=1))

setattr(list_account_contacts_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_contact_found(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_contact_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_contact_not_found(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_account_contact_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_contact_provider_rejected(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_contact_invalid_response(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_contact_defect(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountContactAssociation]:
    return Case.retry(failure, after_seconds)

setattr(get_account_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_account_contact_found_default() -> Case[AccountContactAssociation]:
    return Case.branch_result(FOUND, AccountContactAssociation(id='17', account_id='2', contact_id='3', job_title='Manager'))

setattr(get_account_contact_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_list_memberships_listed(value: ContactListMembershipsPage, failure: Failure | None = None) -> Case[ContactListMembershipsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_list_memberships_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_list_memberships_provider_rejected(value: ContactListMembershipsPage, failure: Failure | None = None) -> Case[ContactListMembershipsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_list_memberships_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_list_memberships_invalid_response(value: ContactListMembershipsPage, failure: Failure | None = None) -> Case[ContactListMembershipsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_list_memberships_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_list_memberships_defect(value: ContactListMembershipsPage, failure: Failure | None = None) -> Case[ContactListMembershipsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_list_memberships_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_list_memberships_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactListMembershipsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_list_memberships_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_list_memberships_listed_default() -> Case[ContactListMembershipsPage]:
    return Case.branch_result(LISTED, ContactListMembershipsPage(memberships=(ContactListMembership(id='42', contact_id='68', list_id='11', status=1),), contact_id='68', offset=0, limit=20, total=1))

setattr(list_contact_list_memberships_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_tags_listed(value: ContactTagAssociations, failure: Failure | None = None) -> Case[ContactTagAssociations]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_tags_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_tags_not_found(value: ContactTagAssociations, failure: Failure | None = None) -> Case[ContactTagAssociations]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_contact_tags_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_tags_provider_rejected(value: ContactTagAssociations, failure: Failure | None = None) -> Case[ContactTagAssociations]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_tags_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_tags_invalid_response(value: ContactTagAssociations, failure: Failure | None = None) -> Case[ContactTagAssociations]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_tags_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_tags_defect(value: ContactTagAssociations, failure: Failure | None = None) -> Case[ContactTagAssociations]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_tags_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_tags_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactTagAssociations]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_tags_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_contact_tags_listed_default() -> Case[ContactTagAssociations]:
    return Case.branch_result(LISTED, ContactTagAssociations(contact_id='68', tags=(ContactTagAssociation(association_id='22', contact_id='68', tag_id='16'),)))

setattr(list_contact_tags_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_connections_listed(value: ConnectionsPage, failure: Failure | None = None) -> Case[ConnectionsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_connections_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_connections_provider_rejected(value: ConnectionsPage, failure: Failure | None = None) -> Case[ConnectionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_connections_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_connections_invalid_response(value: ConnectionsPage, failure: Failure | None = None) -> Case[ConnectionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_connections_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_connections_defect(value: ConnectionsPage, failure: Failure | None = None) -> Case[ConnectionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_connections_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_connections_retry(failure: Failure, after_seconds: float = 0) -> Case[ConnectionsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_connections_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_connections_listed_default() -> Case[ConnectionsPage]:
    return Case.branch_result(LISTED, ConnectionsPage(connections=(ConnectionMetadata(id='1', service='fooCommerce', external_id='store-1', name='Store'),), total=1))

setattr(list_connections_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_connection_found(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_connection_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_connection_not_found(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_connection_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_connection_provider_rejected(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_connection_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_connection_invalid_response(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_connection_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_connection_defect(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_connection_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_connection_retry(failure: Failure, after_seconds: float = 0) -> Case[ConnectionMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_connection_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_connection_found_default() -> Case[ConnectionMetadata]:
    return Case.branch_result(FOUND, ConnectionMetadata(id='1', service='fooCommerce', external_id='store-1', name='Store'))

setattr(get_connection_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deals_listed(value: DealsPage, failure: Failure | None = None) -> Case[DealsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_deals_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deals_provider_rejected(value: DealsPage, failure: Failure | None = None) -> Case[DealsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_deals_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deals_invalid_response(value: DealsPage, failure: Failure | None = None) -> Case[DealsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_deals_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deals_defect(value: DealsPage, failure: Failure | None = None) -> Case[DealsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_deals_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deals_retry(failure: Failure, after_seconds: float = 0) -> Case[DealsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_deals_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_deals_listed_default() -> Case[DealsPage]:
    return Case.branch_result(LISTED, DealsPage(deals=(DealMetadata(id='46', title='Renewal', contact_id='68', stage_id='2', value_minor=45600, currency='USD', status=0),), offset=0, limit=20, total=1))

setattr(list_deals_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_found(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_deal_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_not_found(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_deal_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_provider_rejected(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_deal_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_invalid_response(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_deal_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_defect(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_deal_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_retry(failure: Failure, after_seconds: float = 0) -> Case[DealMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_deal_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_deal_found_default() -> Case[DealMetadata]:
    return Case.branch_result(FOUND, DealMetadata(id='46', title='Renewal', contact_id='68', stage_id='2', value_minor=45600, currency='USD', status=0))

setattr(get_deal_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_customers_listed(value: EcommerceCustomersPage, failure: Failure | None = None) -> Case[EcommerceCustomersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ecommerce_customers_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_customers_provider_rejected(value: EcommerceCustomersPage, failure: Failure | None = None) -> Case[EcommerceCustomersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ecommerce_customers_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_customers_invalid_response(value: EcommerceCustomersPage, failure: Failure | None = None) -> Case[EcommerceCustomersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ecommerce_customers_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_customers_defect(value: EcommerceCustomersPage, failure: Failure | None = None) -> Case[EcommerceCustomersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ecommerce_customers_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceCustomersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ecommerce_customers_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_customers_listed_default() -> Case[EcommerceCustomersPage]:
    return Case.branch_result(LISTED, EcommerceCustomersPage(customers=(EcommerceCustomerMetadata(id='15', connection_id='3', external_id='store-customer-1', email='person@example.com'),), total=1))

setattr(list_ecommerce_customers_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_customer_found(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ecommerce_customer_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_customer_not_found(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ecommerce_customer_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_customer_provider_rejected(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ecommerce_customer_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_customer_invalid_response(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ecommerce_customer_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_customer_defect(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ecommerce_customer_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceCustomerMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_ecommerce_customer_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_customer_found_default() -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(FOUND, EcommerceCustomerMetadata(id='15', connection_id='3', external_id='store-customer-1', email='person@example.com'))

setattr(get_ecommerce_customer_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_orders_listed(value: EcommerceOrdersPage, failure: Failure | None = None) -> Case[EcommerceOrdersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ecommerce_orders_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_orders_provider_rejected(value: EcommerceOrdersPage, failure: Failure | None = None) -> Case[EcommerceOrdersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ecommerce_orders_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_orders_invalid_response(value: EcommerceOrdersPage, failure: Failure | None = None) -> Case[EcommerceOrdersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ecommerce_orders_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_orders_defect(value: EcommerceOrdersPage, failure: Failure | None = None) -> Case[EcommerceOrdersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ecommerce_orders_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_orders_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceOrdersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ecommerce_orders_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_orders_listed_default() -> Case[EcommerceOrdersPage]:
    return Case.branch_result(LISTED, EcommerceOrdersPage(orders=(EcommerceOrderMetadata(id='1', connection_id='3', external_id='store-order-1', customer_id='15', email='person@example.com', currency='USD', total_minor=9111, state=1),), total=1))

setattr(list_ecommerce_orders_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_found(value: EcommerceOrderMetadata, failure: Failure | None = None) -> Case[EcommerceOrderMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ecommerce_order_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_not_found(value: EcommerceOrderMetadata, failure: Failure | None = None) -> Case[EcommerceOrderMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ecommerce_order_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_provider_rejected(value: EcommerceOrderMetadata, failure: Failure | None = None) -> Case[EcommerceOrderMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ecommerce_order_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_invalid_response(value: EcommerceOrderMetadata, failure: Failure | None = None) -> Case[EcommerceOrderMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ecommerce_order_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_defect(value: EcommerceOrderMetadata, failure: Failure | None = None) -> Case[EcommerceOrderMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ecommerce_order_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceOrderMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_ecommerce_order_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_found_default() -> Case[EcommerceOrderMetadata]:
    return Case.branch_result(FOUND, EcommerceOrderMetadata(id='1', connection_id='3', external_id='store-order-1', customer_id='15', email='person@example.com', currency='USD', total_minor=9111, state=1))

setattr(get_ecommerce_order_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_order_products_listed(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ecommerce_order_products_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_order_products_provider_rejected(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ecommerce_order_products_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_order_products_invalid_response(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ecommerce_order_products_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_order_products_defect(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ecommerce_order_products_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_order_products_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceOrderProductsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ecommerce_order_products_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_ecommerce_order_products_listed_default() -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(LISTED, EcommerceOrderProductsPage(products=(EcommerceOrderProductMetadata(id='7', order_id='1', external_id='product-1', name='Skateboard', price_minor=5000, quantity=1),), total=1))

setattr(list_ecommerce_order_products_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_product_found(value: EcommerceOrderProductMetadata, failure: Failure | None = None) -> Case[EcommerceOrderProductMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ecommerce_order_product_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_product_not_found(value: EcommerceOrderProductMetadata, failure: Failure | None = None) -> Case[EcommerceOrderProductMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ecommerce_order_product_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_product_provider_rejected(value: EcommerceOrderProductMetadata, failure: Failure | None = None) -> Case[EcommerceOrderProductMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ecommerce_order_product_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_product_invalid_response(value: EcommerceOrderProductMetadata, failure: Failure | None = None) -> Case[EcommerceOrderProductMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ecommerce_order_product_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_product_defect(value: EcommerceOrderProductMetadata, failure: Failure | None = None) -> Case[EcommerceOrderProductMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ecommerce_order_product_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_product_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceOrderProductMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_ecommerce_order_product_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def get_ecommerce_order_product_found_default() -> Case[EcommerceOrderProductMetadata]:
    return Case.branch_result(FOUND, EcommerceOrderProductMetadata(id='7', order_id='1', external_id='product-1', name='Skateboard', price_minor=5000, quantity=1))

setattr(get_ecommerce_order_product_found_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_products_for_ecommerce_order_listed(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_products_for_ecommerce_order_listed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_products_for_ecommerce_order_not_found(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_products_for_ecommerce_order_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_products_for_ecommerce_order_provider_rejected(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_products_for_ecommerce_order_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_products_for_ecommerce_order_invalid_response(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_products_for_ecommerce_order_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_products_for_ecommerce_order_defect(value: EcommerceOrderProductsPage, failure: Failure | None = None) -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_products_for_ecommerce_order_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_products_for_ecommerce_order_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceOrderProductsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_products_for_ecommerce_order_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def list_products_for_ecommerce_order_listed_default() -> Case[EcommerceOrderProductsPage]:
    return Case.branch_result(LISTED, EcommerceOrderProductsPage(products=(EcommerceOrderProductMetadata(id='7', order_id='1', external_id='product-1', name='Skateboard', price_minor=5000, quantity=1),), total=1))

setattr(list_products_for_ecommerce_order_listed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_deleted(value: AccountDeletion, failure: Failure | None = None) -> Case[AccountDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_account_deleted, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_provider_rejected(value: AccountDeletion, failure: Failure | None = None) -> Case[AccountDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_account_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_invalid_response(value: AccountDeletion, failure: Failure | None = None) -> Case[AccountDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_account_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_defect(value: AccountDeletion, failure: Failure | None = None) -> Case[AccountDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_account_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_account_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_deleted_default() -> Case[AccountDeletion]:
    return Case.branch_result(DELETED, AccountDeletion(account_id='1', deleted=True))

setattr(delete_account_deleted_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_contact_deleted(value: AccountContactDeletion, failure: Failure | None = None) -> Case[AccountContactDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_account_contact_deleted, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_contact_provider_rejected(value: AccountContactDeletion, failure: Failure | None = None) -> Case[AccountContactDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_account_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_contact_invalid_response(value: AccountContactDeletion, failure: Failure | None = None) -> Case[AccountContactDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_account_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_contact_defect(value: AccountContactDeletion, failure: Failure | None = None) -> Case[AccountContactDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_account_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountContactDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_account_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_account_contact_deleted_default() -> Case[AccountContactDeletion]:
    return Case.branch_result(DELETED, AccountContactDeletion(association_id='17', deleted=True))

setattr(delete_account_contact_deleted_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_connection_deleted(value: ConnectionDeletion, failure: Failure | None = None) -> Case[ConnectionDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_connection_deleted, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_connection_provider_rejected(value: ConnectionDeletion, failure: Failure | None = None) -> Case[ConnectionDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_connection_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_connection_invalid_response(value: ConnectionDeletion, failure: Failure | None = None) -> Case[ConnectionDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_connection_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_connection_defect(value: ConnectionDeletion, failure: Failure | None = None) -> Case[ConnectionDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_connection_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_connection_retry(failure: Failure, after_seconds: float = 0) -> Case[ConnectionDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_connection_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_connection_deleted_default() -> Case[ConnectionDeletion]:
    return Case.branch_result(DELETED, ConnectionDeletion(connection_id='1', deleted=True))

setattr(delete_connection_deleted_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_deal_deleted(value: DealDeletion, failure: Failure | None = None) -> Case[DealDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_deal_deleted, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_deal_provider_rejected(value: DealDeletion, failure: Failure | None = None) -> Case[DealDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_deal_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_deal_invalid_response(value: DealDeletion, failure: Failure | None = None) -> Case[DealDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_deal_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_deal_defect(value: DealDeletion, failure: Failure | None = None) -> Case[DealDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_deal_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_deal_retry(failure: Failure, after_seconds: float = 0) -> Case[DealDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_deal_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_deal_deleted_default() -> Case[DealDeletion]:
    return Case.branch_result(DELETED, DealDeletion(deal_id='46', deleted=True))

setattr(delete_deal_deleted_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_ecommerce_customer_deleted(value: EcommerceCustomerDeletion, failure: Failure | None = None) -> Case[EcommerceCustomerDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_ecommerce_customer_deleted, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_ecommerce_customer_provider_rejected(value: EcommerceCustomerDeletion, failure: Failure | None = None) -> Case[EcommerceCustomerDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_ecommerce_customer_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_ecommerce_customer_invalid_response(value: EcommerceCustomerDeletion, failure: Failure | None = None) -> Case[EcommerceCustomerDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_ecommerce_customer_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_ecommerce_customer_defect(value: EcommerceCustomerDeletion, failure: Failure | None = None) -> Case[EcommerceCustomerDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_ecommerce_customer_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_ecommerce_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceCustomerDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_ecommerce_customer_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_ecommerce_customer_deleted_default() -> Case[EcommerceCustomerDeletion]:
    return Case.branch_result(DELETED, EcommerceCustomerDeletion(customer_id='15', deleted=True))

setattr(delete_ecommerce_customer_deleted_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_tag_deleted(value: TagDeletion, failure: Failure | None = None) -> Case[TagDeletion]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_tag_deleted, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_tag_provider_rejected(value: TagDeletion, failure: Failure | None = None) -> Case[TagDeletion]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_tag_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_tag_invalid_response(value: TagDeletion, failure: Failure | None = None) -> Case[TagDeletion]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_tag_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_tag_defect(value: TagDeletion, failure: Failure | None = None) -> Case[TagDeletion]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_tag_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[TagDeletion]:
    return Case.retry(failure, after_seconds)

setattr(delete_tag_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def delete_tag_deleted_default() -> Case[TagDeletion]:
    return Case.branch_result(DELETED, TagDeletion(tag_id='16', deleted=True))

setattr(delete_tag_deleted_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_updated(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_account_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_not_found(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_account_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_provider_rejected(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_account_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_invalid_response(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_account_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_defect(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_account_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_account_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_updated_default() -> Case[AccountMetadata]:
    return Case.branch_result(UPDATED, AccountMetadata(id='1', name='Example Account', account_url='https://example.com'))

setattr(update_account_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_contact_updated(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_account_contact_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_contact_not_found(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_account_contact_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_contact_provider_rejected(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_account_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_contact_invalid_response(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_account_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_contact_defect(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_account_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountContactAssociation]:
    return Case.retry(failure, after_seconds)

setattr(update_account_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_account_contact_updated_default() -> Case[AccountContactAssociation]:
    return Case.branch_result(UPDATED, AccountContactAssociation(id='17', account_id='2', contact_id='3', job_title='Manager'))

setattr(update_account_contact_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_connection_updated(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_connection_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_connection_not_found(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_connection_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_connection_provider_rejected(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_connection_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_connection_invalid_response(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_connection_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_connection_defect(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_connection_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_connection_retry(failure: Failure, after_seconds: float = 0) -> Case[ConnectionMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_connection_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_connection_updated_default() -> Case[ConnectionMetadata]:
    return Case.branch_result(UPDATED, ConnectionMetadata(id='1', service='fooCommerce', external_id='store-1', name='Store'))

setattr(update_connection_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_contact_updated(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_contact_not_found(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_contact_updated_default() -> Case[ContactMetadata]:
    return Case.branch_result(UPDATED, ContactMetadata(id='68', email='ada@example.com', first_name='Ada', last_name='Lovelace'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def sync_contact_synced(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(SYNCED, value, failure)

setattr(sync_contact_synced, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def sync_contact_provider_rejected(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(sync_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def sync_contact_invalid_response(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(sync_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def sync_contact_defect(value: ContactMetadata, failure: Failure | None = None) -> Case[ContactMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(sync_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def sync_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactMetadata]:
    return Case.retry(failure, after_seconds)

setattr(sync_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def sync_contact_synced_default() -> Case[ContactMetadata]:
    return Case.branch_result(SYNCED, ContactMetadata(id='68', email='ada@example.com', first_name='Ada', last_name='Lovelace'))

setattr(sync_contact_synced_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_updated(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_deal_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_not_found(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_deal_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_provider_rejected(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_deal_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_invalid_response(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_deal_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_defect(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_deal_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_retry(failure: Failure, after_seconds: float = 0) -> Case[DealMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_deal_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_updated_default() -> Case[DealMetadata]:
    return Case.branch_result(UPDATED, DealMetadata(id='46', title='Renewal', contact_id='68', stage_id='2', value_minor=45600, currency='USD', status=0))

setattr(update_deal_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_note_updated(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_deal_note_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_note_not_found(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_deal_note_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_note_provider_rejected(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_deal_note_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_note_invalid_response(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_deal_note_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_note_defect(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_deal_note_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_note_retry(failure: Failure, after_seconds: float = 0) -> Case[DealNoteMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_deal_note_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_deal_note_updated_default() -> Case[DealNoteMetadata]:
    return Case.branch_result(UPDATED, DealNoteMetadata(id='91', deal_id='46', text='Follow up'))

setattr(update_deal_note_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_ecommerce_customer_updated(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_ecommerce_customer_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_ecommerce_customer_not_found(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_ecommerce_customer_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_ecommerce_customer_provider_rejected(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_ecommerce_customer_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_ecommerce_customer_invalid_response(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_ecommerce_customer_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_ecommerce_customer_defect(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_ecommerce_customer_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_ecommerce_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceCustomerMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_ecommerce_customer_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_ecommerce_customer_updated_default() -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(UPDATED, EcommerceCustomerMetadata(id='15', connection_id='3', external_id='store-customer-1', email='person@example.com'))

setattr(update_ecommerce_customer_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_tag_updated(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_tag_updated, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_tag_not_found(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_tag_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_tag_provider_rejected(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_tag_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_tag_invalid_response(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_tag_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_tag_defect(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_tag_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[TagMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_tag_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def update_tag_updated_default() -> Case[TagMetadata]:
    return Case.branch_result(UPDATED, TagMetadata(id='16', name='Newsletter', description='Monthly', tag_type='contact'))

setattr(update_tag_updated_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def apply_tag_to_contact_applied(value: ContactTagAssociation, failure: Failure | None = None) -> Case[ContactTagAssociation]:
    return Case.branch_result(APPLIED, value, failure)

setattr(apply_tag_to_contact_applied, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def apply_tag_to_contact_not_found(value: ContactTagAssociation, failure: Failure | None = None) -> Case[ContactTagAssociation]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(apply_tag_to_contact_not_found, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def apply_tag_to_contact_provider_rejected(value: ContactTagAssociation, failure: Failure | None = None) -> Case[ContactTagAssociation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(apply_tag_to_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def apply_tag_to_contact_invalid_response(value: ContactTagAssociation, failure: Failure | None = None) -> Case[ContactTagAssociation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(apply_tag_to_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def apply_tag_to_contact_defect(value: ContactTagAssociation, failure: Failure | None = None) -> Case[ContactTagAssociation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(apply_tag_to_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def apply_tag_to_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactTagAssociation]:
    return Case.retry(failure, after_seconds)

setattr(apply_tag_to_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def apply_tag_to_contact_applied_default() -> Case[ContactTagAssociation]:
    return Case.branch_result(APPLIED, ContactTagAssociation(association_id='22', contact_id='68', tag_id='16'))

setattr(apply_tag_to_contact_applied_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def remove_tag_from_contact_removed(value: ContactTagRemoval, failure: Failure | None = None) -> Case[ContactTagRemoval]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_tag_from_contact_removed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def remove_tag_from_contact_provider_rejected(value: ContactTagRemoval, failure: Failure | None = None) -> Case[ContactTagRemoval]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_tag_from_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def remove_tag_from_contact_invalid_response(value: ContactTagRemoval, failure: Failure | None = None) -> Case[ContactTagRemoval]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_tag_from_contact_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def remove_tag_from_contact_defect(value: ContactTagRemoval, failure: Failure | None = None) -> Case[ContactTagRemoval]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_tag_from_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def remove_tag_from_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactTagRemoval]:
    return Case.retry(failure, after_seconds)

setattr(remove_tag_from_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def remove_tag_from_contact_removed_default() -> Case[ContactTagRemoval]:
    return Case.branch_result(REMOVED, ContactTagRemoval(contact_id='68', tag_id='16', removed=True))

setattr(remove_tag_from_contact_removed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def subscribe_contact_to_list_subscribed(value: ContactListMembership, failure: Failure | None = None) -> Case[ContactListMembership]:
    return Case.branch_result(SUBSCRIBED, value, failure)

setattr(subscribe_contact_to_list_subscribed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def subscribe_contact_to_list_uncertain(value: ContactListMembership, failure: Failure) -> Case[ContactListMembership]:
    return Case.uncertain(value, failure)

setattr(subscribe_contact_to_list_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def subscribe_contact_to_list_provider_rejected(value: ContactListMembership, failure: Failure | None = None) -> Case[ContactListMembership]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(subscribe_contact_to_list_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def subscribe_contact_to_list_defect(value: ContactListMembership, failure: Failure | None = None) -> Case[ContactListMembership]:
    return Case.branch_result(DEFECT, value, failure)

setattr(subscribe_contact_to_list_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def subscribe_contact_to_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactListMembership]:
    return Case.retry(failure, after_seconds)

setattr(subscribe_contact_to_list_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def subscribe_contact_to_list_subscribed_default() -> Case[ContactListMembership]:
    return Case.branch_result(SUBSCRIBED, ContactListMembership(id='42', contact_id='68', list_id='11', status=1))

setattr(subscribe_contact_to_list_subscribed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def unsubscribe_contact_from_list_unsubscribed(value: ContactListMembership, failure: Failure | None = None) -> Case[ContactListMembership]:
    return Case.branch_result(UNSUBSCRIBED, value, failure)

setattr(unsubscribe_contact_from_list_unsubscribed, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def unsubscribe_contact_from_list_uncertain(value: ContactListMembership, failure: Failure) -> Case[ContactListMembership]:
    return Case.uncertain(value, failure)

setattr(unsubscribe_contact_from_list_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def unsubscribe_contact_from_list_provider_rejected(value: ContactListMembership, failure: Failure | None = None) -> Case[ContactListMembership]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unsubscribe_contact_from_list_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def unsubscribe_contact_from_list_defect(value: ContactListMembership, failure: Failure | None = None) -> Case[ContactListMembership]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unsubscribe_contact_from_list_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def unsubscribe_contact_from_list_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactListMembership]:
    return Case.retry(failure, after_seconds)

setattr(unsubscribe_contact_from_list_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def unsubscribe_contact_from_list_unsubscribed_default() -> Case[ContactListMembership]:
    return Case.branch_result(UNSUBSCRIBED, ContactListMembership(id='42', contact_id='68', list_id='11', status=2))

setattr(unsubscribe_contact_from_list_unsubscribed_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_created(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_account_created, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_uncertain(value: AccountMetadata, failure: Failure) -> Case[AccountMetadata]:
    return Case.uncertain(value, failure)

setattr(create_account_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_provider_rejected(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_account_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_defect(value: AccountMetadata, failure: Failure | None = None) -> Case[AccountMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_account_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_account_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_created_default() -> Case[AccountMetadata]:
    return Case.branch_result(CREATED, AccountMetadata(id='1', name='Example Account', account_url='https://example.com'))

setattr(create_account_created_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_contact_created(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_account_contact_created, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_contact_uncertain(value: AccountContactAssociation, failure: Failure) -> Case[AccountContactAssociation]:
    return Case.uncertain(value, failure)

setattr(create_account_contact_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_contact_provider_rejected(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_account_contact_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_contact_defect(value: AccountContactAssociation, failure: Failure | None = None) -> Case[AccountContactAssociation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_account_contact_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountContactAssociation]:
    return Case.retry(failure, after_seconds)

setattr(create_account_contact_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_account_contact_created_default() -> Case[AccountContactAssociation]:
    return Case.branch_result(CREATED, AccountContactAssociation(id='17', account_id='2', contact_id='3', job_title='Manager'))

setattr(create_account_contact_created_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_connection_created(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_connection_created, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_connection_uncertain(value: ConnectionMetadata, failure: Failure) -> Case[ConnectionMetadata]:
    return Case.uncertain(value, failure)

setattr(create_connection_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_connection_provider_rejected(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_connection_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_connection_defect(value: ConnectionMetadata, failure: Failure | None = None) -> Case[ConnectionMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_connection_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_connection_retry(failure: Failure, after_seconds: float = 0) -> Case[ConnectionMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_connection_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_connection_created_default() -> Case[ConnectionMetadata]:
    return Case.branch_result(CREATED, ConnectionMetadata(id='1', service='fooCommerce', external_id='store-1', name='Store'))

setattr(create_connection_created_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_created(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_deal_created, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_uncertain(value: DealMetadata, failure: Failure) -> Case[DealMetadata]:
    return Case.uncertain(value, failure)

setattr(create_deal_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_provider_rejected(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_deal_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_invalid_response(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_deal_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_defect(value: DealMetadata, failure: Failure | None = None) -> Case[DealMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_deal_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_retry(failure: Failure, after_seconds: float = 0) -> Case[DealMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_deal_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_created_default() -> Case[DealMetadata]:
    return Case.branch_result(CREATED, DealMetadata(id='46', title='Renewal', contact_id='68', stage_id='2', value_minor=45600, currency='USD', status=0))

setattr(create_deal_created_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_note_created(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_deal_note_created, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_note_uncertain(value: DealNoteMetadata, failure: Failure) -> Case[DealNoteMetadata]:
    return Case.uncertain(value, failure)

setattr(create_deal_note_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_note_provider_rejected(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_deal_note_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_note_invalid_response(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_deal_note_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_note_defect(value: DealNoteMetadata, failure: Failure | None = None) -> Case[DealNoteMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_deal_note_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_note_retry(failure: Failure, after_seconds: float = 0) -> Case[DealNoteMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_deal_note_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_deal_note_created_default() -> Case[DealNoteMetadata]:
    return Case.branch_result(CREATED, DealNoteMetadata(id='91', deal_id='46', text='Follow up'))

setattr(create_deal_note_created_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_ecommerce_customer_created(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_ecommerce_customer_created, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_ecommerce_customer_uncertain(value: EcommerceCustomerMetadata, failure: Failure) -> Case[EcommerceCustomerMetadata]:
    return Case.uncertain(value, failure)

setattr(create_ecommerce_customer_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_ecommerce_customer_provider_rejected(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_ecommerce_customer_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_ecommerce_customer_defect(value: EcommerceCustomerMetadata, failure: Failure | None = None) -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_ecommerce_customer_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_ecommerce_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceCustomerMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_ecommerce_customer_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_ecommerce_customer_created_default() -> Case[EcommerceCustomerMetadata]:
    return Case.branch_result(CREATED, EcommerceCustomerMetadata(id='15', connection_id='3', external_id='store-customer-1', email='person@example.com'))

setattr(create_ecommerce_customer_created_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_tag_created(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_tag_created, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_tag_uncertain(value: TagMetadata, failure: Failure) -> Case[TagMetadata]:
    return Case.uncertain(value, failure)

setattr(create_tag_uncertain, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_tag_provider_rejected(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_tag_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_tag_invalid_response(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_tag_invalid_response, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_tag_defect(value: TagMetadata, failure: Failure | None = None) -> Case[TagMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_tag_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[TagMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_tag_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def create_tag_created_default() -> Case[TagMetadata]:
    return Case.branch_result(CREATED, TagMetadata(id='16', name='Newsletter', description='Monthly', tag_type='contact'))

setattr(create_tag_created_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def upsert_ecommerce_order_upserted(value: EcommerceOrderUpsertMetadata, failure: Failure | None = None) -> Case[EcommerceOrderUpsertMetadata]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_ecommerce_order_upserted, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def upsert_ecommerce_order_provider_rejected(value: EcommerceOrderUpsertMetadata, failure: Failure | None = None) -> Case[EcommerceOrderUpsertMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_ecommerce_order_provider_rejected, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def upsert_ecommerce_order_defect(value: EcommerceOrderUpsertMetadata, failure: Failure | None = None) -> Case[EcommerceOrderUpsertMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_ecommerce_order_defect, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def upsert_ecommerce_order_retry(failure: Failure, after_seconds: float = 0) -> Case[EcommerceOrderUpsertMetadata]:
    return Case.retry(failure, after_seconds)

setattr(upsert_ecommerce_order_retry, '__module__', "dex_connectors.activecampaign.activecampaignmock")

def upsert_ecommerce_order_upserted_default() -> Case[EcommerceOrderUpsertMetadata]:
    return Case.branch_result(UPSERTED, EcommerceOrderUpsertMetadata(connection_id='3', store_order_id='store-order-1', email='person@example.com'))

setattr(upsert_ecommerce_order_upserted_default, '__module__', "dex_connectors.activecampaign.activecampaignmock")


class Mock:

    def __init__(self, connection_name: str = "activecampaign") -> None:
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.get_contact_script: Query[GetContactInput, ContactMetadata] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.list_accounts_script: Query[ListAccountsInput, AccountsPage] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.get_account_script: Query[GetAccountInput, AccountMetadata] = Query(GET_ACCOUNT_DEFINITION)
        self.get_account_script.default(get_account_found_default())
        self.list_tags_script: Query[ListTagsInput, TagsPage] = Query(LIST_TAGS_DEFINITION)
        self.list_tags_script.default(list_tags_listed_default())
        self.get_tag_script: Query[GetTagInput, TagMetadata] = Query(GET_TAG_DEFINITION)
        self.get_tag_script.default(get_tag_found_default())
        self.list_lists_script: Query[ListListsInput, ListsPage] = Query(LIST_LISTS_DEFINITION)
        self.list_lists_script.default(list_lists_listed_default())
        self.get_list_script: Query[GetListInput, ListMetadata] = Query(GET_LIST_DEFINITION)
        self.get_list_script.default(get_list_found_default())
        self.list_deal_notes_script: Query[ListDealNotesInput, DealNotesPage] = Query(LIST_DEAL_NOTES_DEFINITION)
        self.list_deal_notes_script.default(list_deal_notes_listed_default())
        self.get_deal_note_script: Query[GetDealNoteInput, DealNoteMetadata] = Query(GET_DEAL_NOTE_DEFINITION)
        self.get_deal_note_script.default(get_deal_note_found_default())
        self.list_account_contacts_script: Query[ListAccountContactsInput, AccountContactsPage] = Query(LIST_ACCOUNT_CONTACTS_DEFINITION)
        self.list_account_contacts_script.default(list_account_contacts_listed_default())
        self.get_account_contact_script: Query[GetAccountContactInput, AccountContactAssociation] = Query(GET_ACCOUNT_CONTACT_DEFINITION)
        self.get_account_contact_script.default(get_account_contact_found_default())
        self.list_contact_list_memberships_script: Query[ListContactListMembershipsInput, ContactListMembershipsPage] = Query(LIST_CONTACT_LIST_MEMBERSHIPS_DEFINITION)
        self.list_contact_list_memberships_script.default(list_contact_list_memberships_listed_default())
        self.list_contact_tags_script: Query[ListContactTagsInput, ContactTagAssociations] = Query(LIST_CONTACT_TAGS_DEFINITION)
        self.list_contact_tags_script.default(list_contact_tags_listed_default())
        self.list_connections_script: Query[ListConnectionsInput, ConnectionsPage] = Query(LIST_CONNECTIONS_DEFINITION)
        self.list_connections_script.default(list_connections_listed_default())
        self.get_connection_script: Query[GetConnectionInput, ConnectionMetadata] = Query(GET_CONNECTION_DEFINITION)
        self.get_connection_script.default(get_connection_found_default())
        self.list_deals_script: Query[ListDealsInput, DealsPage] = Query(LIST_DEALS_DEFINITION)
        self.list_deals_script.default(list_deals_listed_default())
        self.get_deal_script: Query[GetDealInput, DealMetadata] = Query(GET_DEAL_DEFINITION)
        self.get_deal_script.default(get_deal_found_default())
        self.list_ecommerce_customers_script: Query[ListEcommerceCustomersInput, EcommerceCustomersPage] = Query(LIST_ECOMMERCE_CUSTOMERS_DEFINITION)
        self.list_ecommerce_customers_script.default(list_ecommerce_customers_listed_default())
        self.get_ecommerce_customer_script: Query[GetEcommerceCustomerInput, EcommerceCustomerMetadata] = Query(GET_ECOMMERCE_CUSTOMER_DEFINITION)
        self.get_ecommerce_customer_script.default(get_ecommerce_customer_found_default())
        self.list_ecommerce_orders_script: Query[ListEcommerceOrdersInput, EcommerceOrdersPage] = Query(LIST_ECOMMERCE_ORDERS_DEFINITION)
        self.list_ecommerce_orders_script.default(list_ecommerce_orders_listed_default())
        self.get_ecommerce_order_script: Query[GetEcommerceOrderInput, EcommerceOrderMetadata] = Query(GET_ECOMMERCE_ORDER_DEFINITION)
        self.get_ecommerce_order_script.default(get_ecommerce_order_found_default())
        self.list_ecommerce_order_products_script: Query[ListEcommerceOrderProductsInput, EcommerceOrderProductsPage] = Query(LIST_ECOMMERCE_ORDER_PRODUCTS_DEFINITION)
        self.list_ecommerce_order_products_script.default(list_ecommerce_order_products_listed_default())
        self.get_ecommerce_order_product_script: Query[GetEcommerceOrderProductInput, EcommerceOrderProductMetadata] = Query(GET_ECOMMERCE_ORDER_PRODUCT_DEFINITION)
        self.get_ecommerce_order_product_script.default(get_ecommerce_order_product_found_default())
        self.list_products_for_ecommerce_order_script: Query[ListProductsForEcommerceOrderInput, EcommerceOrderProductsPage] = Query(LIST_PRODUCTS_FOR_ECOMMERCE_ORDER_DEFINITION)
        self.list_products_for_ecommerce_order_script.default(list_products_for_ecommerce_order_listed_default())
        self.delete_account_script: Mutation[DeleteAccountInput, AccountDeletion] = Mutation(DELETE_ACCOUNT_DEFINITION)
        self.delete_account_script.default(delete_account_deleted_default())
        self.delete_account_contact_script: Mutation[DeleteAccountContactInput, AccountContactDeletion] = Mutation(DELETE_ACCOUNT_CONTACT_DEFINITION)
        self.delete_account_contact_script.default(delete_account_contact_deleted_default())
        self.delete_connection_script: Mutation[DeleteConnectionInput, ConnectionDeletion] = Mutation(DELETE_CONNECTION_DEFINITION)
        self.delete_connection_script.default(delete_connection_deleted_default())
        self.delete_deal_script: Mutation[DeleteDealInput, DealDeletion] = Mutation(DELETE_DEAL_DEFINITION)
        self.delete_deal_script.default(delete_deal_deleted_default())
        self.delete_ecommerce_customer_script: Mutation[DeleteEcommerceCustomerInput, EcommerceCustomerDeletion] = Mutation(DELETE_ECOMMERCE_CUSTOMER_DEFINITION)
        self.delete_ecommerce_customer_script.default(delete_ecommerce_customer_deleted_default())
        self.delete_tag_script: Mutation[DeleteTagInput, TagDeletion] = Mutation(DELETE_TAG_DEFINITION)
        self.delete_tag_script.default(delete_tag_deleted_default())
        self.update_account_script: Mutation[UpdateAccountInput, AccountMetadata] = Mutation(UPDATE_ACCOUNT_DEFINITION)
        self.update_account_script.default(update_account_updated_default())
        self.update_account_contact_script: Mutation[UpdateAccountContactInput, AccountContactAssociation] = Mutation(UPDATE_ACCOUNT_CONTACT_DEFINITION)
        self.update_account_contact_script.default(update_account_contact_updated_default())
        self.update_connection_script: Mutation[UpdateConnectionInput, ConnectionMetadata] = Mutation(UPDATE_CONNECTION_DEFINITION)
        self.update_connection_script.default(update_connection_updated_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactMetadata] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.sync_contact_script: Mutation[SyncContactInput, ContactMetadata] = Mutation(SYNC_CONTACT_DEFINITION)
        self.sync_contact_script.default(sync_contact_synced_default())
        self.update_deal_script: Mutation[UpdateDealInput, DealMetadata] = Mutation(UPDATE_DEAL_DEFINITION)
        self.update_deal_script.default(update_deal_updated_default())
        self.update_deal_note_script: Mutation[UpdateDealNoteInput, DealNoteMetadata] = Mutation(UPDATE_DEAL_NOTE_DEFINITION)
        self.update_deal_note_script.default(update_deal_note_updated_default())
        self.update_ecommerce_customer_script: Mutation[UpdateEcommerceCustomerInput, EcommerceCustomerMetadata] = Mutation(UPDATE_ECOMMERCE_CUSTOMER_DEFINITION)
        self.update_ecommerce_customer_script.default(update_ecommerce_customer_updated_default())
        self.update_tag_script: Mutation[UpdateTagInput, TagMetadata] = Mutation(UPDATE_TAG_DEFINITION)
        self.update_tag_script.default(update_tag_updated_default())
        self.apply_tag_to_contact_script: Mutation[ApplyTagToContactInput, ContactTagAssociation] = Mutation(APPLY_TAG_TO_CONTACT_DEFINITION)
        self.apply_tag_to_contact_script.default(apply_tag_to_contact_applied_default())
        self.remove_tag_from_contact_script: Mutation[RemoveTagFromContactInput, ContactTagRemoval] = Mutation(REMOVE_TAG_FROM_CONTACT_DEFINITION)
        self.remove_tag_from_contact_script.default(remove_tag_from_contact_removed_default())
        self.subscribe_contact_to_list_script: Mutation[SetContactListMembershipInput, ContactListMembership] = Mutation(SUBSCRIBE_CONTACT_TO_LIST_DEFINITION)
        self.subscribe_contact_to_list_script.default(subscribe_contact_to_list_subscribed_default())
        self.unsubscribe_contact_from_list_script: Mutation[SetContactListMembershipInput, ContactListMembership] = Mutation(UNSUBSCRIBE_CONTACT_FROM_LIST_DEFINITION)
        self.unsubscribe_contact_from_list_script.default(unsubscribe_contact_from_list_unsubscribed_default())
        self.create_account_script: Mutation[CreateAccountInput, AccountMetadata] = Mutation(CREATE_ACCOUNT_DEFINITION)
        self.create_account_script.default(create_account_created_default())
        self.create_account_contact_script: Mutation[CreateAccountContactInput, AccountContactAssociation] = Mutation(CREATE_ACCOUNT_CONTACT_DEFINITION)
        self.create_account_contact_script.default(create_account_contact_created_default())
        self.create_connection_script: Mutation[CreateConnectionInput, ConnectionMetadata] = Mutation(CREATE_CONNECTION_DEFINITION)
        self.create_connection_script.default(create_connection_created_default())
        self.create_deal_script: Mutation[CreateDealInput, DealMetadata] = Mutation(CREATE_DEAL_DEFINITION)
        self.create_deal_script.default(create_deal_created_default())
        self.create_deal_note_script: Mutation[CreateDealNoteInput, DealNoteMetadata] = Mutation(CREATE_DEAL_NOTE_DEFINITION)
        self.create_deal_note_script.default(create_deal_note_created_default())
        self.create_ecommerce_customer_script: Mutation[CreateEcommerceCustomerInput, EcommerceCustomerMetadata] = Mutation(CREATE_ECOMMERCE_CUSTOMER_DEFINITION)
        self.create_ecommerce_customer_script.default(create_ecommerce_customer_created_default())
        self.create_tag_script: Mutation[CreateTagInput, TagMetadata] = Mutation(CREATE_TAG_DEFINITION)
        self.create_tag_script.default(create_tag_created_default())
        self.upsert_ecommerce_order_script: Mutation[UpsertEcommerceOrderInput, EcommerceOrderUpsertMetadata] = Mutation(UPSERT_ECOMMERCE_ORDER_DEFINITION)
        self.upsert_ecommerce_order_script.default(upsert_ecommerce_order_upserted_default())
        self._connection = new_connection_with_operations(
            list_contacts=self.list_contacts_script,
            get_contact=self.get_contact_script,
            list_accounts=self.list_accounts_script,
            get_account=self.get_account_script,
            list_tags=self.list_tags_script,
            get_tag=self.get_tag_script,
            list_lists=self.list_lists_script,
            get_list=self.get_list_script,
            list_deal_notes=self.list_deal_notes_script,
            get_deal_note=self.get_deal_note_script,
            list_account_contacts=self.list_account_contacts_script,
            get_account_contact=self.get_account_contact_script,
            list_contact_list_memberships=self.list_contact_list_memberships_script,
            list_contact_tags=self.list_contact_tags_script,
            list_connections=self.list_connections_script,
            get_connection=self.get_connection_script,
            list_deals=self.list_deals_script,
            get_deal=self.get_deal_script,
            list_ecommerce_customers=self.list_ecommerce_customers_script,
            get_ecommerce_customer=self.get_ecommerce_customer_script,
            list_ecommerce_orders=self.list_ecommerce_orders_script,
            get_ecommerce_order=self.get_ecommerce_order_script,
            list_ecommerce_order_products=self.list_ecommerce_order_products_script,
            get_ecommerce_order_product=self.get_ecommerce_order_product_script,
            list_products_for_ecommerce_order=self.list_products_for_ecommerce_order_script,
            delete_account=self.delete_account_script,
            delete_account_contact=self.delete_account_contact_script,
            delete_connection=self.delete_connection_script,
            delete_deal=self.delete_deal_script,
            delete_ecommerce_customer=self.delete_ecommerce_customer_script,
            delete_tag=self.delete_tag_script,
            update_account=self.update_account_script,
            update_account_contact=self.update_account_contact_script,
            update_connection=self.update_connection_script,
            update_contact=self.update_contact_script,
            sync_contact=self.sync_contact_script,
            update_deal=self.update_deal_script,
            update_deal_note=self.update_deal_note_script,
            update_ecommerce_customer=self.update_ecommerce_customer_script,
            update_tag=self.update_tag_script,
            apply_tag_to_contact=self.apply_tag_to_contact_script,
            remove_tag_from_contact=self.remove_tag_from_contact_script,
            subscribe_contact_to_list=self.subscribe_contact_to_list_script,
            unsubscribe_contact_from_list=self.unsubscribe_contact_from_list_script,
            create_account=self.create_account_script,
            create_account_contact=self.create_account_contact_script,
            create_connection=self.create_connection_script,
            create_deal=self.create_deal_script,
            create_deal_note=self.create_deal_note_script,
            create_ecommerce_customer=self.create_ecommerce_customer_script,
            create_tag=self.create_tag_script,
            upsert_ecommerce_order=self.upsert_ecommerce_order_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.activecampaign.activecampaignmock")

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
    "list_accounts_listed",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "get_account_found",
    "get_account_not_found",
    "get_account_provider_rejected",
    "get_account_invalid_response",
    "get_account_defect",
    "get_account_retry",
    "get_account_found_default",
    "list_tags_listed",
    "list_tags_provider_rejected",
    "list_tags_invalid_response",
    "list_tags_defect",
    "list_tags_retry",
    "list_tags_listed_default",
    "get_tag_found",
    "get_tag_not_found",
    "get_tag_provider_rejected",
    "get_tag_invalid_response",
    "get_tag_defect",
    "get_tag_retry",
    "get_tag_found_default",
    "list_lists_listed",
    "list_lists_provider_rejected",
    "list_lists_invalid_response",
    "list_lists_defect",
    "list_lists_retry",
    "list_lists_listed_default",
    "get_list_found",
    "get_list_not_found",
    "get_list_provider_rejected",
    "get_list_invalid_response",
    "get_list_defect",
    "get_list_retry",
    "get_list_found_default",
    "list_deal_notes_listed",
    "list_deal_notes_provider_rejected",
    "list_deal_notes_invalid_response",
    "list_deal_notes_defect",
    "list_deal_notes_retry",
    "list_deal_notes_listed_default",
    "get_deal_note_found",
    "get_deal_note_not_found",
    "get_deal_note_provider_rejected",
    "get_deal_note_invalid_response",
    "get_deal_note_defect",
    "get_deal_note_retry",
    "get_deal_note_found_default",
    "list_account_contacts_listed",
    "list_account_contacts_provider_rejected",
    "list_account_contacts_invalid_response",
    "list_account_contacts_defect",
    "list_account_contacts_retry",
    "list_account_contacts_listed_default",
    "get_account_contact_found",
    "get_account_contact_not_found",
    "get_account_contact_provider_rejected",
    "get_account_contact_invalid_response",
    "get_account_contact_defect",
    "get_account_contact_retry",
    "get_account_contact_found_default",
    "list_contact_list_memberships_listed",
    "list_contact_list_memberships_provider_rejected",
    "list_contact_list_memberships_invalid_response",
    "list_contact_list_memberships_defect",
    "list_contact_list_memberships_retry",
    "list_contact_list_memberships_listed_default",
    "list_contact_tags_listed",
    "list_contact_tags_not_found",
    "list_contact_tags_provider_rejected",
    "list_contact_tags_invalid_response",
    "list_contact_tags_defect",
    "list_contact_tags_retry",
    "list_contact_tags_listed_default",
    "list_connections_listed",
    "list_connections_provider_rejected",
    "list_connections_invalid_response",
    "list_connections_defect",
    "list_connections_retry",
    "list_connections_listed_default",
    "get_connection_found",
    "get_connection_not_found",
    "get_connection_provider_rejected",
    "get_connection_invalid_response",
    "get_connection_defect",
    "get_connection_retry",
    "get_connection_found_default",
    "list_deals_listed",
    "list_deals_provider_rejected",
    "list_deals_invalid_response",
    "list_deals_defect",
    "list_deals_retry",
    "list_deals_listed_default",
    "get_deal_found",
    "get_deal_not_found",
    "get_deal_provider_rejected",
    "get_deal_invalid_response",
    "get_deal_defect",
    "get_deal_retry",
    "get_deal_found_default",
    "list_ecommerce_customers_listed",
    "list_ecommerce_customers_provider_rejected",
    "list_ecommerce_customers_invalid_response",
    "list_ecommerce_customers_defect",
    "list_ecommerce_customers_retry",
    "list_ecommerce_customers_listed_default",
    "get_ecommerce_customer_found",
    "get_ecommerce_customer_not_found",
    "get_ecommerce_customer_provider_rejected",
    "get_ecommerce_customer_invalid_response",
    "get_ecommerce_customer_defect",
    "get_ecommerce_customer_retry",
    "get_ecommerce_customer_found_default",
    "list_ecommerce_orders_listed",
    "list_ecommerce_orders_provider_rejected",
    "list_ecommerce_orders_invalid_response",
    "list_ecommerce_orders_defect",
    "list_ecommerce_orders_retry",
    "list_ecommerce_orders_listed_default",
    "get_ecommerce_order_found",
    "get_ecommerce_order_not_found",
    "get_ecommerce_order_provider_rejected",
    "get_ecommerce_order_invalid_response",
    "get_ecommerce_order_defect",
    "get_ecommerce_order_retry",
    "get_ecommerce_order_found_default",
    "list_ecommerce_order_products_listed",
    "list_ecommerce_order_products_provider_rejected",
    "list_ecommerce_order_products_invalid_response",
    "list_ecommerce_order_products_defect",
    "list_ecommerce_order_products_retry",
    "list_ecommerce_order_products_listed_default",
    "get_ecommerce_order_product_found",
    "get_ecommerce_order_product_not_found",
    "get_ecommerce_order_product_provider_rejected",
    "get_ecommerce_order_product_invalid_response",
    "get_ecommerce_order_product_defect",
    "get_ecommerce_order_product_retry",
    "get_ecommerce_order_product_found_default",
    "list_products_for_ecommerce_order_listed",
    "list_products_for_ecommerce_order_not_found",
    "list_products_for_ecommerce_order_provider_rejected",
    "list_products_for_ecommerce_order_invalid_response",
    "list_products_for_ecommerce_order_defect",
    "list_products_for_ecommerce_order_retry",
    "list_products_for_ecommerce_order_listed_default",
    "delete_account_deleted",
    "delete_account_provider_rejected",
    "delete_account_invalid_response",
    "delete_account_defect",
    "delete_account_retry",
    "delete_account_deleted_default",
    "delete_account_contact_deleted",
    "delete_account_contact_provider_rejected",
    "delete_account_contact_invalid_response",
    "delete_account_contact_defect",
    "delete_account_contact_retry",
    "delete_account_contact_deleted_default",
    "delete_connection_deleted",
    "delete_connection_provider_rejected",
    "delete_connection_invalid_response",
    "delete_connection_defect",
    "delete_connection_retry",
    "delete_connection_deleted_default",
    "delete_deal_deleted",
    "delete_deal_provider_rejected",
    "delete_deal_invalid_response",
    "delete_deal_defect",
    "delete_deal_retry",
    "delete_deal_deleted_default",
    "delete_ecommerce_customer_deleted",
    "delete_ecommerce_customer_provider_rejected",
    "delete_ecommerce_customer_invalid_response",
    "delete_ecommerce_customer_defect",
    "delete_ecommerce_customer_retry",
    "delete_ecommerce_customer_deleted_default",
    "delete_tag_deleted",
    "delete_tag_provider_rejected",
    "delete_tag_invalid_response",
    "delete_tag_defect",
    "delete_tag_retry",
    "delete_tag_deleted_default",
    "update_account_updated",
    "update_account_not_found",
    "update_account_provider_rejected",
    "update_account_invalid_response",
    "update_account_defect",
    "update_account_retry",
    "update_account_updated_default",
    "update_account_contact_updated",
    "update_account_contact_not_found",
    "update_account_contact_provider_rejected",
    "update_account_contact_invalid_response",
    "update_account_contact_defect",
    "update_account_contact_retry",
    "update_account_contact_updated_default",
    "update_connection_updated",
    "update_connection_not_found",
    "update_connection_provider_rejected",
    "update_connection_invalid_response",
    "update_connection_defect",
    "update_connection_retry",
    "update_connection_updated_default",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_invalid_response",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_updated_default",
    "sync_contact_synced",
    "sync_contact_provider_rejected",
    "sync_contact_invalid_response",
    "sync_contact_defect",
    "sync_contact_retry",
    "sync_contact_synced_default",
    "update_deal_updated",
    "update_deal_not_found",
    "update_deal_provider_rejected",
    "update_deal_invalid_response",
    "update_deal_defect",
    "update_deal_retry",
    "update_deal_updated_default",
    "update_deal_note_updated",
    "update_deal_note_not_found",
    "update_deal_note_provider_rejected",
    "update_deal_note_invalid_response",
    "update_deal_note_defect",
    "update_deal_note_retry",
    "update_deal_note_updated_default",
    "update_ecommerce_customer_updated",
    "update_ecommerce_customer_not_found",
    "update_ecommerce_customer_provider_rejected",
    "update_ecommerce_customer_invalid_response",
    "update_ecommerce_customer_defect",
    "update_ecommerce_customer_retry",
    "update_ecommerce_customer_updated_default",
    "update_tag_updated",
    "update_tag_not_found",
    "update_tag_provider_rejected",
    "update_tag_invalid_response",
    "update_tag_defect",
    "update_tag_retry",
    "update_tag_updated_default",
    "apply_tag_to_contact_applied",
    "apply_tag_to_contact_not_found",
    "apply_tag_to_contact_provider_rejected",
    "apply_tag_to_contact_invalid_response",
    "apply_tag_to_contact_defect",
    "apply_tag_to_contact_retry",
    "apply_tag_to_contact_applied_default",
    "remove_tag_from_contact_removed",
    "remove_tag_from_contact_provider_rejected",
    "remove_tag_from_contact_invalid_response",
    "remove_tag_from_contact_defect",
    "remove_tag_from_contact_retry",
    "remove_tag_from_contact_removed_default",
    "subscribe_contact_to_list_subscribed",
    "subscribe_contact_to_list_uncertain",
    "subscribe_contact_to_list_provider_rejected",
    "subscribe_contact_to_list_defect",
    "subscribe_contact_to_list_retry",
    "subscribe_contact_to_list_subscribed_default",
    "unsubscribe_contact_from_list_unsubscribed",
    "unsubscribe_contact_from_list_uncertain",
    "unsubscribe_contact_from_list_provider_rejected",
    "unsubscribe_contact_from_list_defect",
    "unsubscribe_contact_from_list_retry",
    "unsubscribe_contact_from_list_unsubscribed_default",
    "create_account_created",
    "create_account_uncertain",
    "create_account_provider_rejected",
    "create_account_defect",
    "create_account_retry",
    "create_account_created_default",
    "create_account_contact_created",
    "create_account_contact_uncertain",
    "create_account_contact_provider_rejected",
    "create_account_contact_defect",
    "create_account_contact_retry",
    "create_account_contact_created_default",
    "create_connection_created",
    "create_connection_uncertain",
    "create_connection_provider_rejected",
    "create_connection_defect",
    "create_connection_retry",
    "create_connection_created_default",
    "create_deal_created",
    "create_deal_uncertain",
    "create_deal_provider_rejected",
    "create_deal_invalid_response",
    "create_deal_defect",
    "create_deal_retry",
    "create_deal_created_default",
    "create_deal_note_created",
    "create_deal_note_uncertain",
    "create_deal_note_provider_rejected",
    "create_deal_note_invalid_response",
    "create_deal_note_defect",
    "create_deal_note_retry",
    "create_deal_note_created_default",
    "create_ecommerce_customer_created",
    "create_ecommerce_customer_uncertain",
    "create_ecommerce_customer_provider_rejected",
    "create_ecommerce_customer_defect",
    "create_ecommerce_customer_retry",
    "create_ecommerce_customer_created_default",
    "create_tag_created",
    "create_tag_uncertain",
    "create_tag_provider_rejected",
    "create_tag_invalid_response",
    "create_tag_defect",
    "create_tag_retry",
    "create_tag_created_default",
    "upsert_ecommerce_order_upserted",
    "upsert_ecommerce_order_provider_rejected",
    "upsert_ecommerce_order_defect",
    "upsert_ecommerce_order_retry",
    "upsert_ecommerce_order_upserted_default",
]
