# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Contact, ContactIDInput, ContactJobOutput, CreateListInput, DeletedListOutput, GetStatsInput, ListContactsInput, ListIDInput, ListListsInput, ListListsOutput, ListTemplatesInput, MarketingList, SearchContactsInput, SearchContactsOutput, SendMailInput, SendMailOutput, StatsDay, StatsOutput, Template, TemplatesOutput, UpdateListInput, UpsertContactInput
from .definitions import CONNECTOR_ID, ACCEPTED, CREATED, CREATE_LIST_DEFINITION, DEFECT, DELETED, DELETE_CONTACT_DEFINITION, DELETE_LIST_DEFINITION, FOUND, GET_CONTACT_DEFINITION, GET_LIST_DEFINITION, GET_STATS_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CONTACTS_DEFINITION, LIST_LISTS_DEFINITION, LIST_TEMPLATES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, QUEUED, SEARCH_CONTACTS_DEFINITION, SEND_MAIL_DEFINITION, UNCERTAIN, UPDATED, UPDATE_LIST_DEFINITION, UPSERT_CONTACT_DEFINITION

def get_stats_found(value: StatsOutput, failure: Failure | None = None) -> Case[StatsOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_stats_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_stats_provider_rejected(value: StatsOutput, failure: Failure | None = None) -> Case[StatsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_stats_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_stats_invalid_response(value: StatsOutput, failure: Failure | None = None) -> Case[StatsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_stats_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_stats_defect(value: StatsOutput, failure: Failure | None = None) -> Case[StatsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_stats_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_stats_retry(failure: Failure, after_seconds: float = 0) -> Case[StatsOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_stats_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_stats_found_default() -> Case[StatsOutput]:
    return Case.branch_result(FOUND, StatsOutput(days=(StatsDay(date='2026-10-27', requests=8, delivered=7),)))

setattr(get_stats_found_default, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_templates_listed(value: TemplatesOutput, failure: Failure | None = None) -> Case[TemplatesOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_templates_listed, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_templates_provider_rejected(value: TemplatesOutput, failure: Failure | None = None) -> Case[TemplatesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_templates_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_templates_invalid_response(value: TemplatesOutput, failure: Failure | None = None) -> Case[TemplatesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_templates_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_templates_defect(value: TemplatesOutput, failure: Failure | None = None) -> Case[TemplatesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_templates_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_templates_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplatesOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_templates_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_templates_listed_default() -> Case[TemplatesOutput]:
    return Case.branch_result(LISTED, TemplatesOutput(templates=(Template(id='d-meridian', name='Meridian receipt', generation='dynamic'),), count=1))

setattr(list_templates_listed_default, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_contact_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_contact_not_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_contact_invalid_response(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_contact_found_contact() -> Case[Contact]:
    return Case.branch_result(FOUND, Contact(id='c-123', email='priya@example.com'))

setattr(get_contact_found_contact, '__module__', "dex_connectors.sendgrid.sendgridmock")

def search_contacts_found(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_contacts_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def search_contacts_provider_rejected(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_contacts_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def search_contacts_invalid_response(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_contacts_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def search_contacts_defect(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_contacts_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def search_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchContactsOutput]:
    return Case.retry(failure, after_seconds)

setattr(search_contacts_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def search_contacts_contacts_found() -> Case[SearchContactsOutput]:
    return Case.branch_result(FOUND, SearchContactsOutput(contacts=(Contact(id='c-123', email='priya@example.com'),), count=1))

setattr(search_contacts_contacts_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_contacts_listed(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_contacts_provider_rejected(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_contacts_invalid_response(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_contacts_defect(value: SearchContactsOutput, failure: Failure | None = None) -> Case[SearchContactsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchContactsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_contacts_recent_contacts() -> Case[SearchContactsOutput]:
    return Case.branch_result(LISTED, SearchContactsOutput(contacts=(Contact(id='c-123', email='priya@example.com'),), count=1))

setattr(list_contacts_recent_contacts, '__module__', "dex_connectors.sendgrid.sendgridmock")

def upsert_contact_queued(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(QUEUED, value, failure)

setattr(upsert_contact_queued, '__module__', "dex_connectors.sendgrid.sendgridmock")

def upsert_contact_provider_rejected(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_contact_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def upsert_contact_invalid_response(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_contact_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def upsert_contact_defect(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_contact_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def upsert_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactJobOutput]:
    return Case.retry(failure, after_seconds)

setattr(upsert_contact_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def upsert_contact_contact_queued() -> Case[ContactJobOutput]:
    return Case.branch_result(QUEUED, ContactJobOutput(job_id='job-123'))

setattr(upsert_contact_contact_queued, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_contact_queued(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(QUEUED, value, failure)

setattr(delete_contact_queued, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_contact_provider_rejected(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_contact_invalid_response(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_contact_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_contact_defect(value: ContactJobOutput, failure: Failure | None = None) -> Case[ContactJobOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactJobOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_contact_contact_deletion_queued() -> Case[ContactJobOutput]:
    return Case.branch_result(QUEUED, ContactJobOutput(job_id='job-456'))

setattr(delete_contact_contact_deletion_queued, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_list_found(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_list_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_list_not_found(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_list_not_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_list_provider_rejected(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_list_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_list_invalid_response(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_list_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_list_defect(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_list_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_list_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketingList]:
    return Case.retry(failure, after_seconds)

setattr(get_list_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def get_list_found_list() -> Case[MarketingList]:
    return Case.branch_result(FOUND, MarketingList(id='list-123', name='Customers', contact_count=3))

setattr(get_list_found_list, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_lists_listed(value: ListListsOutput, failure: Failure | None = None) -> Case[ListListsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_lists_listed, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_lists_provider_rejected(value: ListListsOutput, failure: Failure | None = None) -> Case[ListListsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_lists_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_lists_invalid_response(value: ListListsOutput, failure: Failure | None = None) -> Case[ListListsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_lists_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_lists_defect(value: ListListsOutput, failure: Failure | None = None) -> Case[ListListsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_lists_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_lists_retry(failure: Failure, after_seconds: float = 0) -> Case[ListListsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_lists_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def list_lists_listed_lists() -> Case[ListListsOutput]:
    return Case.paged(LISTED, (ListListsOutput(lists=(MarketingList(id='list-123', name='Customers', contact_count=3),), count=3, next_page_token='list-page-2'), ListListsOutput(lists=(MarketingList(id='list-456', name='Partners', contact_count=2),), count=3, next_page_token='list-page-3'), ListListsOutput(lists=(MarketingList(id='list-789', name='Alumni', contact_count=1),), count=3)))

setattr(list_lists_listed_lists, '__module__', "dex_connectors.sendgrid.sendgridmock")

def update_list_updated(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_list_updated, '__module__', "dex_connectors.sendgrid.sendgridmock")

def update_list_not_found(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_list_not_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def update_list_provider_rejected(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_list_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def update_list_invalid_response(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_list_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def update_list_defect(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_list_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def update_list_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketingList]:
    return Case.retry(failure, after_seconds)

setattr(update_list_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def update_list_renamed_list() -> Case[MarketingList]:
    return Case.branch_result(UPDATED, MarketingList(id='list-123', name='Active Customers', contact_count=3))

setattr(update_list_renamed_list, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_list_deleted(value: DeletedListOutput, failure: Failure | None = None) -> Case[DeletedListOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_list_deleted, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_list_not_found(value: DeletedListOutput, failure: Failure | None = None) -> Case[DeletedListOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_list_not_found, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_list_provider_rejected(value: DeletedListOutput, failure: Failure | None = None) -> Case[DeletedListOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_list_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_list_invalid_response(value: DeletedListOutput, failure: Failure | None = None) -> Case[DeletedListOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_list_invalid_response, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_list_defect(value: DeletedListOutput, failure: Failure | None = None) -> Case[DeletedListOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_list_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_list_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedListOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_list_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def delete_list_deleted_list() -> Case[DeletedListOutput]:
    return Case.branch_result(DELETED, DeletedListOutput(id='list-123'))

setattr(delete_list_deleted_list, '__module__', "dex_connectors.sendgrid.sendgridmock")

def create_list_created(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_list_created, '__module__', "dex_connectors.sendgrid.sendgridmock")

def create_list_provider_rejected(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_list_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def create_list_uncertain(value: MarketingList, failure: Failure) -> Case[MarketingList]:
    return Case.uncertain(value, failure)

setattr(create_list_uncertain, '__module__', "dex_connectors.sendgrid.sendgridmock")

def create_list_defect(value: MarketingList, failure: Failure | None = None) -> Case[MarketingList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_list_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def create_list_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketingList]:
    return Case.retry(failure, after_seconds)

setattr(create_list_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def create_list_created_list() -> Case[MarketingList]:
    return Case.branch_result(CREATED, MarketingList(id='list-123', name='Customers', contact_count=0))

setattr(create_list_created_list, '__module__', "dex_connectors.sendgrid.sendgridmock")

def send_mail_accepted(value: SendMailOutput, failure: Failure | None = None) -> Case[SendMailOutput]:
    return Case.branch_result(ACCEPTED, value, failure)

setattr(send_mail_accepted, '__module__', "dex_connectors.sendgrid.sendgridmock")

def send_mail_provider_rejected(value: SendMailOutput, failure: Failure | None = None) -> Case[SendMailOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_mail_provider_rejected, '__module__', "dex_connectors.sendgrid.sendgridmock")

def send_mail_uncertain(value: SendMailOutput, failure: Failure) -> Case[SendMailOutput]:
    return Case.uncertain(value, failure)

setattr(send_mail_uncertain, '__module__', "dex_connectors.sendgrid.sendgridmock")

def send_mail_defect(value: SendMailOutput, failure: Failure | None = None) -> Case[SendMailOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_mail_defect, '__module__', "dex_connectors.sendgrid.sendgridmock")

def send_mail_retry(failure: Failure, after_seconds: float = 0) -> Case[SendMailOutput]:
    return Case.retry(failure, after_seconds)

setattr(send_mail_retry, '__module__', "dex_connectors.sendgrid.sendgridmock")

def send_mail_accepted_mail() -> Case[SendMailOutput]:
    return Case.branch_result(ACCEPTED, SendMailOutput(accepted=True))

setattr(send_mail_accepted_mail, '__module__', "dex_connectors.sendgrid.sendgridmock")


class Mock:

    def __init__(self, connection_name: str = "sendgrid") -> None:
        self.get_stats_script: Query[GetStatsInput, StatsOutput] = Query(GET_STATS_DEFINITION)
        self.get_stats_script.default(get_stats_found_default())
        self.list_templates_script: Query[ListTemplatesInput, TemplatesOutput] = Query(LIST_TEMPLATES_DEFINITION)
        self.list_templates_script.default(list_templates_listed_default())
        self.get_contact_script: Query[ContactIDInput, Contact] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_contact())
        self.search_contacts_script: Query[SearchContactsInput, SearchContactsOutput] = Query(SEARCH_CONTACTS_DEFINITION)
        self.search_contacts_script.default(search_contacts_contacts_found())
        self.list_contacts_script: Query[ListContactsInput, SearchContactsOutput] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_recent_contacts())
        self.upsert_contact_script: Mutation[UpsertContactInput, ContactJobOutput] = Mutation(UPSERT_CONTACT_DEFINITION)
        self.upsert_contact_script.default(upsert_contact_contact_queued())
        self.delete_contact_script: Mutation[ContactIDInput, ContactJobOutput] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_contact_deletion_queued())
        self.get_list_script: Query[ListIDInput, MarketingList] = Query(GET_LIST_DEFINITION)
        self.get_list_script.default(get_list_found_list())
        self.list_lists_script: Query[ListListsInput, ListListsOutput] = Query(LIST_LISTS_DEFINITION)
        self.list_lists_script.default(list_lists_listed_lists())
        self.update_list_script: Mutation[UpdateListInput, MarketingList] = Mutation(UPDATE_LIST_DEFINITION)
        self.update_list_script.default(update_list_renamed_list())
        self.delete_list_script: Mutation[ListIDInput, DeletedListOutput] = Mutation(DELETE_LIST_DEFINITION)
        self.delete_list_script.default(delete_list_deleted_list())
        self.create_list_script: Mutation[CreateListInput, MarketingList] = Mutation(CREATE_LIST_DEFINITION)
        self.create_list_script.default(create_list_created_list())
        self.send_mail_script: Mutation[SendMailInput, SendMailOutput] = Mutation(SEND_MAIL_DEFINITION)
        self.send_mail_script.default(send_mail_accepted_mail())
        self._connection = new_connection_with_operations(
            get_stats=self.get_stats_script,
            list_templates=self.list_templates_script,
            get_contact=self.get_contact_script,
            search_contacts=self.search_contacts_script,
            list_contacts=self.list_contacts_script,
            upsert_contact=self.upsert_contact_script,
            delete_contact=self.delete_contact_script,
            get_list=self.get_list_script,
            list_lists=self.list_lists_script,
            update_list=self.update_list_script,
            delete_list=self.delete_list_script,
            create_list=self.create_list_script,
            send_mail=self.send_mail_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.sendgrid.sendgridmock")

__all__ = [
    "Mock",
    "get_stats_found",
    "get_stats_provider_rejected",
    "get_stats_invalid_response",
    "get_stats_defect",
    "get_stats_retry",
    "get_stats_found_default",
    "list_templates_listed",
    "list_templates_provider_rejected",
    "list_templates_invalid_response",
    "list_templates_defect",
    "list_templates_retry",
    "list_templates_listed_default",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_found_contact",
    "search_contacts_found",
    "search_contacts_provider_rejected",
    "search_contacts_invalid_response",
    "search_contacts_defect",
    "search_contacts_retry",
    "search_contacts_contacts_found",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_recent_contacts",
    "upsert_contact_queued",
    "upsert_contact_provider_rejected",
    "upsert_contact_invalid_response",
    "upsert_contact_defect",
    "upsert_contact_retry",
    "upsert_contact_contact_queued",
    "delete_contact_queued",
    "delete_contact_provider_rejected",
    "delete_contact_invalid_response",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_contact_deletion_queued",
    "get_list_found",
    "get_list_not_found",
    "get_list_provider_rejected",
    "get_list_invalid_response",
    "get_list_defect",
    "get_list_retry",
    "get_list_found_list",
    "list_lists_listed",
    "list_lists_provider_rejected",
    "list_lists_invalid_response",
    "list_lists_defect",
    "list_lists_retry",
    "list_lists_listed_lists",
    "update_list_updated",
    "update_list_not_found",
    "update_list_provider_rejected",
    "update_list_invalid_response",
    "update_list_defect",
    "update_list_retry",
    "update_list_renamed_list",
    "delete_list_deleted",
    "delete_list_not_found",
    "delete_list_provider_rejected",
    "delete_list_invalid_response",
    "delete_list_defect",
    "delete_list_retry",
    "delete_list_deleted_list",
    "create_list_created",
    "create_list_provider_rejected",
    "create_list_uncertain",
    "create_list_defect",
    "create_list_retry",
    "create_list_created_list",
    "send_mail_accepted",
    "send_mail_provider_rejected",
    "send_mail_uncertain",
    "send_mail_defect",
    "send_mail_retry",
    "send_mail_accepted_mail",
]
