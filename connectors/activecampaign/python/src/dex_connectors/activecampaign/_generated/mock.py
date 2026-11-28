# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccountMetadata, AccountsPage, ContactMetadata, ContactsPage, DealNoteMetadata, DealNotesPage, GetAccountInput, GetContactInput, GetDealNoteInput, GetListInput, GetTagInput, ListAccountsInput, ListContactsInput, ListDealNotesInput, ListListsInput, ListMetadata, ListTagsInput, ListsPage, TagMetadata, TagsPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_ACCOUNT_DEFINITION, GET_CONTACT_DEFINITION, GET_DEAL_NOTE_DEFINITION, GET_LIST_DEFINITION, GET_TAG_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_DEAL_NOTES_DEFINITION, LIST_LISTS_DEFINITION, LIST_TAGS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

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
]
