# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Contact, ContactsPage, CreateContactInput, CreateOpportunityInput, CreateRecordInput, CreatedContact, CreatedOpportunity, CreatedRecord, DeleteContactInput, DeleteOpportunityInput, DeleteRecordInput, DeletedContact, DeletedOpportunity, DeletedRecord, GetContactInput, GetOpportunityInput, GetRecordInput, ListContactsInput, ListOpportunitiesInput, ListRecordsInput, OpportunitiesPage, Opportunity, Partner, PartnerSearchPage, Record, RecordsPage, SearchPartnersInput, UpdateContactInput, UpdateOpportunityInput, UpdateRecordInput, UpdatedContact, UpdatedOpportunity, UpdatedRecord
from .definitions import CONNECTOR_ID, CREATED, CREATE_CONTACT_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_RECORD_DEFINITION, DEFECT, DELETED, DELETE_CONTACT_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, DELETE_RECORD_DEFINITION, FOUND, GET_CONTACT_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_RECORD_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CONTACTS_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_RECORDS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCH_PARTNERS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CONTACT_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION, UPDATE_RECORD_DEFINITION

def search_partners_found(value: PartnerSearchPage, failure: Failure | None = None) -> Case[PartnerSearchPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_partners_found, '__module__', "dex_connectors.odoo.odoomock")

def search_partners_provider_rejected(value: PartnerSearchPage, failure: Failure | None = None) -> Case[PartnerSearchPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_partners_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def search_partners_invalid_response(value: PartnerSearchPage, failure: Failure | None = None) -> Case[PartnerSearchPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_partners_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def search_partners_defect(value: PartnerSearchPage, failure: Failure | None = None) -> Case[PartnerSearchPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_partners_defect, '__module__', "dex_connectors.odoo.odoomock")

def search_partners_retry(failure: Failure, after_seconds: float = 0) -> Case[PartnerSearchPage]:
    return Case.retry(failure, after_seconds)

setattr(search_partners_retry, '__module__', "dex_connectors.odoo.odoomock")

def search_partners_found_default() -> Case[PartnerSearchPage]:
    return Case.branch_result(FOUND, PartnerSearchPage(partners=(Partner(id=42, name='Acme Company'),)))

setattr(search_partners_found_default, '__module__', "dex_connectors.odoo.odoomock")

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.odoo.odoomock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.odoo.odoomock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.odoo.odoomock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(Contact(id=42, name='Acme Company', email='contact@example.com', phone='4155550100'),)))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.odoo.odoomock")

def get_contact_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.odoo.odoomock")

def get_contact_not_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.odoo.odoomock")

def get_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def get_contact_invalid_response(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def get_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.odoo.odoomock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.odoo.odoomock")

def get_contact_found_default() -> Case[Contact]:
    return Case.branch_result(FOUND, Contact(id=42, name='Acme Company', email='contact@example.com', phone='4155550100'))

setattr(get_contact_found_default, '__module__', "dex_connectors.odoo.odoomock")

def create_contact_created(value: CreatedContact, failure: Failure | None = None) -> Case[CreatedContact]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.odoo.odoomock")

def create_contact_provider_rejected(value: CreatedContact, failure: Failure | None = None) -> Case[CreatedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def create_contact_defect(value: CreatedContact, failure: Failure | None = None) -> Case[CreatedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.odoo.odoomock")

def create_contact_uncertain(value: CreatedContact, failure: Failure) -> Case[CreatedContact]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.odoo.odoomock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedContact]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.odoo.odoomock")

def create_contact_created_default() -> Case[CreatedContact]:
    return Case.branch_result(CREATED, CreatedContact(id=42))

setattr(create_contact_created_default, '__module__', "dex_connectors.odoo.odoomock")

def update_contact_updated(value: UpdatedContact, failure: Failure | None = None) -> Case[UpdatedContact]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.odoo.odoomock")

def update_contact_not_found(value: UpdatedContact, failure: Failure | None = None) -> Case[UpdatedContact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.odoo.odoomock")

def update_contact_provider_rejected(value: UpdatedContact, failure: Failure | None = None) -> Case[UpdatedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def update_contact_invalid_response(value: UpdatedContact, failure: Failure | None = None) -> Case[UpdatedContact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def update_contact_defect(value: UpdatedContact, failure: Failure | None = None) -> Case[UpdatedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.odoo.odoomock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedContact]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.odoo.odoomock")

def update_contact_updated_default() -> Case[UpdatedContact]:
    return Case.branch_result(UPDATED, UpdatedContact(id=42))

setattr(update_contact_updated_default, '__module__', "dex_connectors.odoo.odoomock")

def delete_contact_deleted(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.odoo.odoomock")

def delete_contact_not_found(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.odoo.odoomock")

def delete_contact_provider_rejected(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def delete_contact_invalid_response(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_contact_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def delete_contact_defect(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.odoo.odoomock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContact]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.odoo.odoomock")

def delete_contact_deleted_default() -> Case[DeletedContact]:
    return Case.branch_result(DELETED, DeletedContact(id=42))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.odoo.odoomock")

def list_opportunities_listed(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_opportunities_listed, '__module__', "dex_connectors.odoo.odoomock")

def list_opportunities_provider_rejected(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_opportunities_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def list_opportunities_invalid_response(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_opportunities_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def list_opportunities_defect(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_opportunities_defect, '__module__', "dex_connectors.odoo.odoomock")

def list_opportunities_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunitiesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_opportunities_retry, '__module__', "dex_connectors.odoo.odoomock")

def list_opportunities_listed_default() -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, OpportunitiesPage(opportunities=(Opportunity(id=73, name='Example opportunity', email_from='lead@example.com', phone='4155550100'),)))

setattr(list_opportunities_listed_default, '__module__', "dex_connectors.odoo.odoomock")

def get_opportunity_found(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_opportunity_found, '__module__', "dex_connectors.odoo.odoomock")

def get_opportunity_not_found(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_opportunity_not_found, '__module__', "dex_connectors.odoo.odoomock")

def get_opportunity_provider_rejected(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_opportunity_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def get_opportunity_invalid_response(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_opportunity_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def get_opportunity_defect(value: Opportunity, failure: Failure | None = None) -> Case[Opportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_opportunity_defect, '__module__', "dex_connectors.odoo.odoomock")

def get_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[Opportunity]:
    return Case.retry(failure, after_seconds)

setattr(get_opportunity_retry, '__module__', "dex_connectors.odoo.odoomock")

def get_opportunity_found_default() -> Case[Opportunity]:
    return Case.branch_result(FOUND, Opportunity(id=73, name='Example opportunity', email_from='lead@example.com', phone='4155550100'))

setattr(get_opportunity_found_default, '__module__', "dex_connectors.odoo.odoomock")

def create_opportunity_created(value: CreatedOpportunity, failure: Failure | None = None) -> Case[CreatedOpportunity]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_opportunity_created, '__module__', "dex_connectors.odoo.odoomock")

def create_opportunity_provider_rejected(value: CreatedOpportunity, failure: Failure | None = None) -> Case[CreatedOpportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_opportunity_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def create_opportunity_defect(value: CreatedOpportunity, failure: Failure | None = None) -> Case[CreatedOpportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_opportunity_defect, '__module__', "dex_connectors.odoo.odoomock")

def create_opportunity_uncertain(value: CreatedOpportunity, failure: Failure) -> Case[CreatedOpportunity]:
    return Case.uncertain(value, failure)

setattr(create_opportunity_uncertain, '__module__', "dex_connectors.odoo.odoomock")

def create_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedOpportunity]:
    return Case.retry(failure, after_seconds)

setattr(create_opportunity_retry, '__module__', "dex_connectors.odoo.odoomock")

def create_opportunity_created_default() -> Case[CreatedOpportunity]:
    return Case.branch_result(CREATED, CreatedOpportunity(id=73))

setattr(create_opportunity_created_default, '__module__', "dex_connectors.odoo.odoomock")

def update_opportunity_updated(value: UpdatedOpportunity, failure: Failure | None = None) -> Case[UpdatedOpportunity]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_opportunity_updated, '__module__', "dex_connectors.odoo.odoomock")

def update_opportunity_not_found(value: UpdatedOpportunity, failure: Failure | None = None) -> Case[UpdatedOpportunity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_opportunity_not_found, '__module__', "dex_connectors.odoo.odoomock")

def update_opportunity_provider_rejected(value: UpdatedOpportunity, failure: Failure | None = None) -> Case[UpdatedOpportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_opportunity_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def update_opportunity_invalid_response(value: UpdatedOpportunity, failure: Failure | None = None) -> Case[UpdatedOpportunity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_opportunity_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def update_opportunity_defect(value: UpdatedOpportunity, failure: Failure | None = None) -> Case[UpdatedOpportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_opportunity_defect, '__module__', "dex_connectors.odoo.odoomock")

def update_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedOpportunity]:
    return Case.retry(failure, after_seconds)

setattr(update_opportunity_retry, '__module__', "dex_connectors.odoo.odoomock")

def update_opportunity_updated_default() -> Case[UpdatedOpportunity]:
    return Case.branch_result(UPDATED, UpdatedOpportunity(id=73))

setattr(update_opportunity_updated_default, '__module__', "dex_connectors.odoo.odoomock")

def delete_opportunity_deleted(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_opportunity_deleted, '__module__', "dex_connectors.odoo.odoomock")

def delete_opportunity_not_found(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_opportunity_not_found, '__module__', "dex_connectors.odoo.odoomock")

def delete_opportunity_provider_rejected(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_opportunity_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def delete_opportunity_invalid_response(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_opportunity_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def delete_opportunity_defect(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_opportunity_defect, '__module__', "dex_connectors.odoo.odoomock")

def delete_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedOpportunity]:
    return Case.retry(failure, after_seconds)

setattr(delete_opportunity_retry, '__module__', "dex_connectors.odoo.odoomock")

def delete_opportunity_deleted_default() -> Case[DeletedOpportunity]:
    return Case.branch_result(DELETED, DeletedOpportunity(id=73))

setattr(delete_opportunity_deleted_default, '__module__', "dex_connectors.odoo.odoomock")

def list_records_listed(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_records_listed, '__module__', "dex_connectors.odoo.odoomock")

def list_records_provider_rejected(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_records_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def list_records_invalid_response(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_records_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def list_records_defect(value: RecordsPage, failure: Failure | None = None) -> Case[RecordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_records_defect, '__module__', "dex_connectors.odoo.odoomock")

def list_records_retry(failure: Failure, after_seconds: float = 0) -> Case[RecordsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_records_retry, '__module__', "dex_connectors.odoo.odoomock")

def list_records_listed_default() -> Case[RecordsPage]:
    return Case.branch_result(LISTED, RecordsPage(records=(Record(id=42, fields={'summary': 'Call customer'}),)))

setattr(list_records_listed_default, '__module__', "dex_connectors.odoo.odoomock")

def get_record_found(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_record_found, '__module__', "dex_connectors.odoo.odoomock")

def get_record_not_found(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_record_not_found, '__module__', "dex_connectors.odoo.odoomock")

def get_record_provider_rejected(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_record_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def get_record_invalid_response(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_record_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def get_record_defect(value: Record, failure: Failure | None = None) -> Case[Record]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_record_defect, '__module__', "dex_connectors.odoo.odoomock")

def get_record_retry(failure: Failure, after_seconds: float = 0) -> Case[Record]:
    return Case.retry(failure, after_seconds)

setattr(get_record_retry, '__module__', "dex_connectors.odoo.odoomock")

def get_record_found_default() -> Case[Record]:
    return Case.branch_result(FOUND, Record(id=42, fields={'name': 'Acme Company'}))

setattr(get_record_found_default, '__module__', "dex_connectors.odoo.odoomock")

def create_record_created(value: CreatedRecord, failure: Failure | None = None) -> Case[CreatedRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_record_created, '__module__', "dex_connectors.odoo.odoomock")

def create_record_provider_rejected(value: CreatedRecord, failure: Failure | None = None) -> Case[CreatedRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_record_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def create_record_defect(value: CreatedRecord, failure: Failure | None = None) -> Case[CreatedRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_record_defect, '__module__', "dex_connectors.odoo.odoomock")

def create_record_uncertain(value: CreatedRecord, failure: Failure) -> Case[CreatedRecord]:
    return Case.uncertain(value, failure)

setattr(create_record_uncertain, '__module__', "dex_connectors.odoo.odoomock")

def create_record_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_record_retry, '__module__', "dex_connectors.odoo.odoomock")

def create_record_created_default() -> Case[CreatedRecord]:
    return Case.branch_result(CREATED, CreatedRecord(id=42))

setattr(create_record_created_default, '__module__', "dex_connectors.odoo.odoomock")

def update_record_updated(value: UpdatedRecord, failure: Failure | None = None) -> Case[UpdatedRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_record_updated, '__module__', "dex_connectors.odoo.odoomock")

def update_record_not_found(value: UpdatedRecord, failure: Failure | None = None) -> Case[UpdatedRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_record_not_found, '__module__', "dex_connectors.odoo.odoomock")

def update_record_provider_rejected(value: UpdatedRecord, failure: Failure | None = None) -> Case[UpdatedRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_record_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def update_record_invalid_response(value: UpdatedRecord, failure: Failure | None = None) -> Case[UpdatedRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_record_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def update_record_defect(value: UpdatedRecord, failure: Failure | None = None) -> Case[UpdatedRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_record_defect, '__module__', "dex_connectors.odoo.odoomock")

def update_record_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_record_retry, '__module__', "dex_connectors.odoo.odoomock")

def update_record_updated_default() -> Case[UpdatedRecord]:
    return Case.branch_result(UPDATED, UpdatedRecord(id=42))

setattr(update_record_updated_default, '__module__', "dex_connectors.odoo.odoomock")

def delete_record_deleted(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_record_deleted, '__module__', "dex_connectors.odoo.odoomock")

def delete_record_not_found(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_record_not_found, '__module__', "dex_connectors.odoo.odoomock")

def delete_record_provider_rejected(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_record_provider_rejected, '__module__', "dex_connectors.odoo.odoomock")

def delete_record_invalid_response(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_record_invalid_response, '__module__', "dex_connectors.odoo.odoomock")

def delete_record_defect(value: DeletedRecord, failure: Failure | None = None) -> Case[DeletedRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_record_defect, '__module__', "dex_connectors.odoo.odoomock")

def delete_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_record_retry, '__module__', "dex_connectors.odoo.odoomock")

def delete_record_deleted_default() -> Case[DeletedRecord]:
    return Case.branch_result(DELETED, DeletedRecord(id=42))

setattr(delete_record_deleted_default, '__module__', "dex_connectors.odoo.odoomock")


class Mock:

    def __init__(self, connection_name: str = "odoo") -> None:
        self.search_partners_script: Query[SearchPartnersInput, PartnerSearchPage] = Query(SEARCH_PARTNERS_DEFINITION)
        self.search_partners_script.default(search_partners_found_default())
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.get_contact_script: Query[GetContactInput, Contact] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.create_contact_script: Mutation[CreateContactInput, CreatedContact] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_created_default())
        self.update_contact_script: Mutation[UpdateContactInput, UpdatedContact] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, DeletedContact] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self.list_opportunities_script: Query[ListOpportunitiesInput, OpportunitiesPage] = Query(LIST_OPPORTUNITIES_DEFINITION)
        self.list_opportunities_script.default(list_opportunities_listed_default())
        self.get_opportunity_script: Query[GetOpportunityInput, Opportunity] = Query(GET_OPPORTUNITY_DEFINITION)
        self.get_opportunity_script.default(get_opportunity_found_default())
        self.create_opportunity_script: Mutation[CreateOpportunityInput, CreatedOpportunity] = Mutation(CREATE_OPPORTUNITY_DEFINITION)
        self.create_opportunity_script.default(create_opportunity_created_default())
        self.update_opportunity_script: Mutation[UpdateOpportunityInput, UpdatedOpportunity] = Mutation(UPDATE_OPPORTUNITY_DEFINITION)
        self.update_opportunity_script.default(update_opportunity_updated_default())
        self.delete_opportunity_script: Mutation[DeleteOpportunityInput, DeletedOpportunity] = Mutation(DELETE_OPPORTUNITY_DEFINITION)
        self.delete_opportunity_script.default(delete_opportunity_deleted_default())
        self.list_records_script: Query[ListRecordsInput, RecordsPage] = Query(LIST_RECORDS_DEFINITION)
        self.list_records_script.default(list_records_listed_default())
        self.get_record_script: Query[GetRecordInput, Record] = Query(GET_RECORD_DEFINITION)
        self.get_record_script.default(get_record_found_default())
        self.create_record_script: Mutation[CreateRecordInput, CreatedRecord] = Mutation(CREATE_RECORD_DEFINITION)
        self.create_record_script.default(create_record_created_default())
        self.update_record_script: Mutation[UpdateRecordInput, UpdatedRecord] = Mutation(UPDATE_RECORD_DEFINITION)
        self.update_record_script.default(update_record_updated_default())
        self.delete_record_script: Mutation[DeleteRecordInput, DeletedRecord] = Mutation(DELETE_RECORD_DEFINITION)
        self.delete_record_script.default(delete_record_deleted_default())
        self._connection = new_connection_with_operations(
            search_partners=self.search_partners_script,
            list_contacts=self.list_contacts_script,
            get_contact=self.get_contact_script,
            create_contact=self.create_contact_script,
            update_contact=self.update_contact_script,
            delete_contact=self.delete_contact_script,
            list_opportunities=self.list_opportunities_script,
            get_opportunity=self.get_opportunity_script,
            create_opportunity=self.create_opportunity_script,
            update_opportunity=self.update_opportunity_script,
            delete_opportunity=self.delete_opportunity_script,
            list_records=self.list_records_script,
            get_record=self.get_record_script,
            create_record=self.create_record_script,
            update_record=self.update_record_script,
            delete_record=self.delete_record_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.odoo.odoomock")

__all__ = [
    "Mock",
    "search_partners_found",
    "search_partners_provider_rejected",
    "search_partners_invalid_response",
    "search_partners_defect",
    "search_partners_retry",
    "search_partners_found_default",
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
    "delete_contact_invalid_response",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
    "list_opportunities_listed",
    "list_opportunities_provider_rejected",
    "list_opportunities_invalid_response",
    "list_opportunities_defect",
    "list_opportunities_retry",
    "list_opportunities_listed_default",
    "get_opportunity_found",
    "get_opportunity_not_found",
    "get_opportunity_provider_rejected",
    "get_opportunity_invalid_response",
    "get_opportunity_defect",
    "get_opportunity_retry",
    "get_opportunity_found_default",
    "create_opportunity_created",
    "create_opportunity_provider_rejected",
    "create_opportunity_defect",
    "create_opportunity_uncertain",
    "create_opportunity_retry",
    "create_opportunity_created_default",
    "update_opportunity_updated",
    "update_opportunity_not_found",
    "update_opportunity_provider_rejected",
    "update_opportunity_invalid_response",
    "update_opportunity_defect",
    "update_opportunity_retry",
    "update_opportunity_updated_default",
    "delete_opportunity_deleted",
    "delete_opportunity_not_found",
    "delete_opportunity_provider_rejected",
    "delete_opportunity_invalid_response",
    "delete_opportunity_defect",
    "delete_opportunity_retry",
    "delete_opportunity_deleted_default",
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
    "delete_record_invalid_response",
    "delete_record_defect",
    "delete_record_retry",
    "delete_record_deleted_default",
]
