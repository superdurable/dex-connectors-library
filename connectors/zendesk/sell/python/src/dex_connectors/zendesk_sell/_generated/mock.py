# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateLeadInput, CreateRecordInput, DeleteLeadInput, DeleteLeadOutput, DeleteRecordInput, DeleteRecordOutput, GetLeadInput, GetRecordInput, LeadMetadata, LeadsPage, ListLeadsInput, ListRecordsInput, RecordsPage, SellRecord, UpdateLeadInput, UpdateRecordInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_LEAD_DEFINITION, CREATE_RECORD_DEFINITION, DEFECT, DELETED, DELETE_LEAD_DEFINITION, DELETE_RECORD_DEFINITION, FOUND, GET_LEAD_DEFINITION, GET_RECORD_DEFINITION, INVALID_RESPONSE, LISTED, LIST_LEADS_DEFINITION, LIST_RECORDS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_LEAD_DEFINITION, UPDATE_RECORD_DEFINITION

def list_records_listed(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_records_listed, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_records_provider_rejected(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_records_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_records_invalid_response(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_records_invalid_response, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_records_defect(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_records_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_records_retry(failure: Failure, after_seconds: float = 0) -> Case[RecordsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_records_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_records_listed_default() -> Case[RecordsPage]:
    return Case.branch_result(LISTED, RecordsPage(resource='contacts', records=(SellRecord(id=144, resource='contacts', name='Ada Lovelace', email_address='ada@example.com'),), page=1, per_page=20))

setattr(list_records_listed_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_record_found(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_record_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_record_not_found(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_record_not_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_record_provider_rejected(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_record_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_record_invalid_response(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_record_invalid_response, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_record_defect(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_record_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_record_retry(failure: Failure, after_seconds: float = 0) -> Case[SellRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_record_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_record_found_default() -> Case[SellRecord]:
    return Case.branch_result(FOUND, SellRecord(id=144, resource='contacts', name='Ada Lovelace', email_address='ada@example.com'))

setattr(get_record_found_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_record_created(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_record_created, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_record_provider_rejected(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_record_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_record_defect(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_record_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_record_uncertain(value: SellRecord, failure: Failure) -> Case[SellRecord]:
    return Case.uncertain(value, failure)

setattr(create_record_uncertain, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_record_retry(failure: Failure, after_seconds: float = 0) -> Case[SellRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_record_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_record_created_default() -> Case[SellRecord]:
    return Case.branch_result(CREATED, SellRecord(id=144, resource='contacts', name='Ada Lovelace', email_address='ada@example.com'))

setattr(create_record_created_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_record_updated(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_record_updated, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_record_not_found(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_record_not_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_record_provider_rejected(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_record_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_record_invalid_response(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_record_invalid_response, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_record_defect(value: SellRecord, failure: Failure | None = None) -> Case[SellRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_record_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_record_retry(failure: Failure, after_seconds: float = 0) -> Case[SellRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_record_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_record_updated_default() -> Case[SellRecord]:
    return Case.branch_result(UPDATED, SellRecord(id=144, resource='contacts', name='Ada Lovelace', email_address='ada@example.com'))

setattr(update_record_updated_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_record_deleted(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_record_deleted, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_record_not_found(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_record_not_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_record_provider_rejected(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_record_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_record_defect(value: DeleteRecordOutput, failure: Failure | None = None) -> Case[DeleteRecordOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_record_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteRecordOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_record_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_record_deleted_default() -> Case[DeleteRecordOutput]:
    return Case.branch_result(DELETED, DeleteRecordOutput(resource='contacts', record_id='144'))

setattr(delete_record_deleted_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_lead_created(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_lead_created, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_lead_provider_rejected(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_lead_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_lead_defect(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_lead_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_lead_uncertain(value: LeadMetadata, failure: Failure) -> Case[LeadMetadata]:
    return Case.uncertain(value, failure)

setattr(create_lead_uncertain, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadMetadata]:
    return Case.retry(failure, after_seconds)

setattr(create_lead_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def create_lead_created_default() -> Case[LeadMetadata]:
    return Case.branch_result(CREATED, LeadMetadata(id=144, first_name='Ada', last_name='Lovelace', email_address='ada@example.com', organization_name='Example Co'))

setattr(create_lead_created_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_lead_updated(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_lead_updated, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_lead_not_found(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_lead_not_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_lead_provider_rejected(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_lead_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_lead_invalid_response(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_lead_invalid_response, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_lead_defect(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_lead_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadMetadata]:
    return Case.retry(failure, after_seconds)

setattr(update_lead_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def update_lead_updated_default() -> Case[LeadMetadata]:
    return Case.branch_result(UPDATED, LeadMetadata(id=144, first_name='Ada', last_name='Lovelace', email_address='ada@example.com', organization_name='Example Co'))

setattr(update_lead_updated_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_lead_deleted(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_lead_deleted, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_lead_not_found(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_lead_not_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_lead_provider_rejected(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_lead_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_lead_defect(value: DeleteLeadOutput, failure: Failure | None = None) -> Case[DeleteLeadOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_lead_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteLeadOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_lead_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def delete_lead_deleted_default() -> Case[DeleteLeadOutput]:
    return Case.branch_result(DELETED, DeleteLeadOutput(lead_id='144'))

setattr(delete_lead_deleted_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_leads_listed(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_leads_listed, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_leads_provider_rejected(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_leads_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_leads_invalid_response(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_leads_invalid_response, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_leads_defect(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_leads_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_leads_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_leads_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def list_leads_listed_default() -> Case[LeadsPage]:
    return Case.branch_result(LISTED, LeadsPage(leads=(LeadMetadata(id=144, first_name='Ada', last_name='Lovelace', email_address='ada@example.com', organization_name='Example Co'),), page=1, per_page=20))

setattr(list_leads_listed_default, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_lead_found(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_lead_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_lead_not_found(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_lead_not_found, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_lead_provider_rejected(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_lead_provider_rejected, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_lead_invalid_response(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_lead_invalid_response, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_lead_defect(value: LeadMetadata, failure: Failure | None = None) -> Case[LeadMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_lead_defect, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_lead_retry, '__module__', "dex_connectors.zendesk_sell.sellmock")

def get_lead_found_default() -> Case[LeadMetadata]:
    return Case.branch_result(FOUND, LeadMetadata(id=144, first_name='Ada', last_name='Lovelace', email_address='ada@example.com', organization_name='Example Co'))

setattr(get_lead_found_default, '__module__', "dex_connectors.zendesk_sell.sellmock")


class Mock:

    def __init__(self, connection_name: str = "zendesk-sell") -> None:
        self.list_records_script: Query[ListRecordsInput, RecordsPage] = Query(LIST_RECORDS_DEFINITION)
        self.list_records_script.default(list_records_listed_default())
        self.get_record_script: Query[GetRecordInput, SellRecord] = Query(GET_RECORD_DEFINITION)
        self.get_record_script.default(get_record_found_default())
        self.create_record_script: Mutation[CreateRecordInput, SellRecord] = Mutation(CREATE_RECORD_DEFINITION)
        self.create_record_script.default(create_record_created_default())
        self.update_record_script: Mutation[UpdateRecordInput, SellRecord] = Mutation(UPDATE_RECORD_DEFINITION)
        self.update_record_script.default(update_record_updated_default())
        self.delete_record_script: Mutation[DeleteRecordInput, DeleteRecordOutput] = Mutation(DELETE_RECORD_DEFINITION)
        self.delete_record_script.default(delete_record_deleted_default())
        self.create_lead_script: Mutation[CreateLeadInput, LeadMetadata] = Mutation(CREATE_LEAD_DEFINITION)
        self.create_lead_script.default(create_lead_created_default())
        self.update_lead_script: Mutation[UpdateLeadInput, LeadMetadata] = Mutation(UPDATE_LEAD_DEFINITION)
        self.update_lead_script.default(update_lead_updated_default())
        self.delete_lead_script: Mutation[DeleteLeadInput, DeleteLeadOutput] = Mutation(DELETE_LEAD_DEFINITION)
        self.delete_lead_script.default(delete_lead_deleted_default())
        self.list_leads_script: Query[ListLeadsInput, LeadsPage] = Query(LIST_LEADS_DEFINITION)
        self.list_leads_script.default(list_leads_listed_default())
        self.get_lead_script: Query[GetLeadInput, LeadMetadata] = Query(GET_LEAD_DEFINITION)
        self.get_lead_script.default(get_lead_found_default())
        self._connection = new_connection_with_operations(
            list_records=self.list_records_script,
            get_record=self.get_record_script,
            create_record=self.create_record_script,
            update_record=self.update_record_script,
            delete_record=self.delete_record_script,
            create_lead=self.create_lead_script,
            update_lead=self.update_lead_script,
            delete_lead=self.delete_lead_script,
            list_leads=self.list_leads_script,
            get_lead=self.get_lead_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.zendesk_sell.sellmock")

__all__ = [
    "Mock",
    "list_records_listed",
    "list_records_provider_rejected",
    "list_records_invalid_response",
    "list_records_defect",
    "list_records_retry",
    "list_records_listed_default",
    "get_record_found",
    "get_record_not_found",
    "get_record_provider_rejected",
    "get_record_invalid_response",
    "get_record_defect",
    "get_record_retry",
    "get_record_found_default",
    "create_record_created",
    "create_record_provider_rejected",
    "create_record_defect",
    "create_record_uncertain",
    "create_record_retry",
    "create_record_created_default",
    "update_record_updated",
    "update_record_not_found",
    "update_record_provider_rejected",
    "update_record_invalid_response",
    "update_record_defect",
    "update_record_retry",
    "update_record_updated_default",
    "delete_record_deleted",
    "delete_record_not_found",
    "delete_record_provider_rejected",
    "delete_record_defect",
    "delete_record_retry",
    "delete_record_deleted_default",
    "create_lead_created",
    "create_lead_provider_rejected",
    "create_lead_defect",
    "create_lead_uncertain",
    "create_lead_retry",
    "create_lead_created_default",
    "update_lead_updated",
    "update_lead_not_found",
    "update_lead_provider_rejected",
    "update_lead_invalid_response",
    "update_lead_defect",
    "update_lead_retry",
    "update_lead_updated_default",
    "delete_lead_deleted",
    "delete_lead_not_found",
    "delete_lead_provider_rejected",
    "delete_lead_defect",
    "delete_lead_retry",
    "delete_lead_deleted_default",
    "list_leads_listed",
    "list_leads_provider_rejected",
    "list_leads_invalid_response",
    "list_leads_defect",
    "list_leads_retry",
    "list_leads_listed_default",
    "get_lead_found",
    "get_lead_not_found",
    "get_lead_provider_rejected",
    "get_lead_invalid_response",
    "get_lead_defect",
    "get_lead_retry",
    "get_lead_found_default",
]
