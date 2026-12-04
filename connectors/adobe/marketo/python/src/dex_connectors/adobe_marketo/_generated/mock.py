# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ActivityMetadata, ActivityPage, ActivityPagingToken, ActivityType, ActivityTypes, CompanyProfile, CompanyWriteResult, CreateCompanyInput, CreateLeadInput, CreateOpportunityInput, CreatedLead, DeleteCompanyInput, DeleteOpportunityInput, DeletedCompany, DeletedOpportunity, FindLeadsByEmailInput, GetActivityPagingTokenInput, GetCompanyByExternalIDInput, GetLeadInput, GetOpportunityByExternalIDInput, LeadProfile, LeadProfilesPage, ListActivitiesInput, ListActivityTypesInput, OpportunityProfile, OpportunityWriteResult, SyncedLead, UpdateLeadInput, UpdatedLead, UpsertCompanyInput, UpsertLeadByEmailInput, UpsertOpportunityInput
from .definitions import CONNECTOR_ID, PROVIDER, ALREADY_EXISTS, CREATED, CREATE_COMPANY_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, DEFECT, DELETED, DELETE_COMPANY_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, FIND_LEADS_BY_EMAIL_DEFINITION, FOUND, GET_ACTIVITY_PAGING_TOKEN_DEFINITION, GET_COMPANY_BY_EXTERNAL_ID_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_BY_EXTERNAL_ID_DEFINITION, INVALID_RESPONSE, LIST_ACTIVITIES_DEFINITION, LIST_ACTIVITY_TYPES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SYNCED, UNCERTAIN, UPDATED, UPDATE_LEAD_DEFINITION, UPSERT_COMPANY_DEFINITION, UPSERT_LEAD_BY_EMAIL_DEFINITION, UPSERT_OPPORTUNITY_DEFINITION

def get_opportunity_by_external_id_found(value: OpportunityProfile, failure: Failure | None = None) -> Case[OpportunityProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_opportunity_by_external_id_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_opportunity_by_external_id_not_found(value: OpportunityProfile, failure: Failure | None = None) -> Case[OpportunityProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_opportunity_by_external_id_not_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_opportunity_by_external_id_provider_rejected(value: OpportunityProfile, failure: Failure | None = None) -> Case[OpportunityProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_opportunity_by_external_id_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_opportunity_by_external_id_invalid_response(value: OpportunityProfile, failure: Failure | None = None) -> Case[OpportunityProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_opportunity_by_external_id_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_opportunity_by_external_id_defect(value: OpportunityProfile, failure: Failure | None = None) -> Case[OpportunityProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_opportunity_by_external_id_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_opportunity_by_external_id_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_opportunity_by_external_id_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_opportunity_by_external_id_found_default() -> Case[OpportunityProfile]:
    return Case.branch_result(FOUND, OpportunityProfile(marketo_guid='dff23271-f996-47d7-984f-f2676861b5fa', name='Sample Opportunity'))

setattr(get_opportunity_by_external_id_found_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_opportunity_created(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_opportunity_created, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_opportunity_already_exists(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_opportunity_already_exists, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_opportunity_provider_rejected(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_opportunity_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_opportunity_uncertain(value: OpportunityWriteResult, failure: Failure) -> Case[OpportunityWriteResult]:
    return Case.uncertain(value, failure)

setattr(create_opportunity_uncertain, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_opportunity_defect(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_opportunity_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_opportunity_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_opportunity_created_default() -> Case[OpportunityWriteResult]:
    return Case.branch_result(CREATED, OpportunityWriteResult(marketo_guid='dff23271-f996-47d7-984f-f2676861b5fa', status='created'))

setattr(create_opportunity_created_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_opportunity_synced(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(SYNCED, value, failure)

setattr(upsert_opportunity_synced, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_opportunity_provider_rejected(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_opportunity_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_opportunity_invalid_response(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_opportunity_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_opportunity_defect(value: OpportunityWriteResult, failure: Failure | None = None) -> Case[OpportunityWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_opportunity_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(upsert_opportunity_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_opportunity_synced_default() -> Case[OpportunityWriteResult]:
    return Case.branch_result(SYNCED, OpportunityWriteResult(marketo_guid='dff23271-f996-47d7-984f-f2676861b5fa', status='updated'))

setattr(upsert_opportunity_synced_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_opportunity_deleted(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_opportunity_deleted, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_opportunity_provider_rejected(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_opportunity_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_opportunity_invalid_response(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_opportunity_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_opportunity_defect(value: DeletedOpportunity, failure: Failure | None = None) -> Case[DeletedOpportunity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_opportunity_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedOpportunity]:
    return Case.retry(failure, after_seconds)

setattr(delete_opportunity_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_opportunity_deleted_default() -> Case[DeletedOpportunity]:
    return Case.branch_result(DELETED, DeletedOpportunity(deleted=True))

setattr(delete_opportunity_deleted_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_company_by_external_id_found(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_company_by_external_id_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_company_by_external_id_not_found(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_company_by_external_id_not_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_company_by_external_id_provider_rejected(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_company_by_external_id_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_company_by_external_id_invalid_response(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_company_by_external_id_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_company_by_external_id_defect(value: CompanyProfile, failure: Failure | None = None) -> Case[CompanyProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_company_by_external_id_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_company_by_external_id_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_company_by_external_id_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_company_by_external_id_found_default() -> Case[CompanyProfile]:
    return Case.branch_result(FOUND, CompanyProfile(id=3433, company='Sample Company'))

setattr(get_company_by_external_id_found_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_company_created(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_company_created, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_company_already_exists(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_company_already_exists, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_company_provider_rejected(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_company_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_company_uncertain(value: CompanyWriteResult, failure: Failure) -> Case[CompanyWriteResult]:
    return Case.uncertain(value, failure)

setattr(create_company_uncertain, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_company_defect(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_company_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_company_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_company_created_default() -> Case[CompanyWriteResult]:
    return Case.branch_result(CREATED, CompanyWriteResult(id=3433, status='created'))

setattr(create_company_created_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_company_synced(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(SYNCED, value, failure)

setattr(upsert_company_synced, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_company_provider_rejected(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_company_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_company_invalid_response(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_company_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_company_defect(value: CompanyWriteResult, failure: Failure | None = None) -> Case[CompanyWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_company_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_company_retry(failure: Failure, after_seconds: float = 0) -> Case[CompanyWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(upsert_company_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_company_synced_default() -> Case[CompanyWriteResult]:
    return Case.branch_result(SYNCED, CompanyWriteResult(id=3433, status='updated'))

setattr(upsert_company_synced_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_company_deleted(value: DeletedCompany, failure: Failure | None = None) -> Case[DeletedCompany]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_company_deleted, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_company_provider_rejected(value: DeletedCompany, failure: Failure | None = None) -> Case[DeletedCompany]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_company_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_company_invalid_response(value: DeletedCompany, failure: Failure | None = None) -> Case[DeletedCompany]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_company_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_company_defect(value: DeletedCompany, failure: Failure | None = None) -> Case[DeletedCompany]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_company_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_company_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCompany]:
    return Case.retry(failure, after_seconds)

setattr(delete_company_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def delete_company_deleted_default() -> Case[DeletedCompany]:
    return Case.branch_result(DELETED, DeletedCompany(deleted=True))

setattr(delete_company_deleted_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_activity_paging_token_found(value: ActivityPagingToken, failure: Failure | None = None) -> Case[ActivityPagingToken]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_activity_paging_token_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_activity_paging_token_provider_rejected(value: ActivityPagingToken, failure: Failure | None = None) -> Case[ActivityPagingToken]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_activity_paging_token_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_activity_paging_token_invalid_response(value: ActivityPagingToken, failure: Failure | None = None) -> Case[ActivityPagingToken]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_activity_paging_token_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_activity_paging_token_defect(value: ActivityPagingToken, failure: Failure | None = None) -> Case[ActivityPagingToken]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_activity_paging_token_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_activity_paging_token_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivityPagingToken]:
    return Case.retry(failure, after_seconds)

setattr(get_activity_paging_token_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_activity_paging_token_found_default() -> Case[ActivityPagingToken]:
    return Case.branch_result(FOUND, ActivityPagingToken(next_page_token='SAMPLE_ACTIVITY_CURSOR'))

setattr(get_activity_paging_token_found_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activity_types_found(value: ActivityTypes, failure: Failure | None = None) -> Case[ActivityTypes]:
    return Case.branch_result(FOUND, value, failure)

setattr(list_activity_types_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activity_types_provider_rejected(value: ActivityTypes, failure: Failure | None = None) -> Case[ActivityTypes]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_activity_types_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activity_types_invalid_response(value: ActivityTypes, failure: Failure | None = None) -> Case[ActivityTypes]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_activity_types_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activity_types_defect(value: ActivityTypes, failure: Failure | None = None) -> Case[ActivityTypes]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_activity_types_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activity_types_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivityTypes]:
    return Case.retry(failure, after_seconds)

setattr(list_activity_types_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activity_types_found_default() -> Case[ActivityTypes]:
    return Case.branch_result(FOUND, ActivityTypes(types=(ActivityType(id=2, name='Fill Out Form'),)))

setattr(list_activity_types_found_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activities_found(value: ActivityPage, failure: Failure | None = None) -> Case[ActivityPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(list_activities_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activities_provider_rejected(value: ActivityPage, failure: Failure | None = None) -> Case[ActivityPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_activities_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activities_invalid_response(value: ActivityPage, failure: Failure | None = None) -> Case[ActivityPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_activities_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activities_defect(value: ActivityPage, failure: Failure | None = None) -> Case[ActivityPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_activities_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activities_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivityPage]:
    return Case.retry(failure, after_seconds)

setattr(list_activities_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def list_activities_found_default() -> Case[ActivityPage]:
    return Case.branch_result(FOUND, ActivityPage(activities=(ActivityMetadata(marketo_guid='102988', lead_id=318581, activity_type_id=2, activity_date='2026-01-01T00:00:00Z'),), next_page_token='SAMPLE_NEXT_CURSOR', more_result=False))

setattr(list_activities_found_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_lead_created(value: CreatedLead, failure: Failure | None = None) -> Case[CreatedLead]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_lead_created, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_lead_already_exists(value: CreatedLead, failure: Failure | None = None) -> Case[CreatedLead]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_lead_already_exists, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_lead_provider_rejected(value: CreatedLead, failure: Failure | None = None) -> Case[CreatedLead]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_lead_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_lead_uncertain(value: CreatedLead, failure: Failure) -> Case[CreatedLead]:
    return Case.uncertain(value, failure)

setattr(create_lead_uncertain, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_lead_defect(value: CreatedLead, failure: Failure | None = None) -> Case[CreatedLead]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_lead_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedLead]:
    return Case.retry(failure, after_seconds)

setattr(create_lead_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def create_lead_created_default() -> Case[CreatedLead]:
    return Case.branch_result(CREATED, CreatedLead(id=318582, status='created'))

setattr(create_lead_created_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_lead_by_email_synced(value: SyncedLead, failure: Failure | None = None) -> Case[SyncedLead]:
    return Case.branch_result(SYNCED, value, failure)

setattr(upsert_lead_by_email_synced, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_lead_by_email_provider_rejected(value: SyncedLead, failure: Failure | None = None) -> Case[SyncedLead]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_lead_by_email_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_lead_by_email_invalid_response(value: SyncedLead, failure: Failure | None = None) -> Case[SyncedLead]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_lead_by_email_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_lead_by_email_defect(value: SyncedLead, failure: Failure | None = None) -> Case[SyncedLead]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_lead_by_email_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_lead_by_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SyncedLead]:
    return Case.retry(failure, after_seconds)

setattr(upsert_lead_by_email_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def upsert_lead_by_email_synced_default() -> Case[SyncedLead]:
    return Case.branch_result(SYNCED, SyncedLead(id=318581, status='updated'))

setattr(upsert_lead_by_email_synced_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_lead_found(value: LeadProfile, failure: Failure | None = None) -> Case[LeadProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_lead_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_lead_not_found(value: LeadProfile, failure: Failure | None = None) -> Case[LeadProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_lead_not_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_lead_provider_rejected(value: LeadProfile, failure: Failure | None = None) -> Case[LeadProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_lead_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_lead_invalid_response(value: LeadProfile, failure: Failure | None = None) -> Case[LeadProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_lead_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_lead_defect(value: LeadProfile, failure: Failure | None = None) -> Case[LeadProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_lead_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_lead_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def get_lead_found_default() -> Case[LeadProfile]:
    return Case.branch_result(FOUND, LeadProfile(id=318581, first_name='Sample', last_name='Lead'))

setattr(get_lead_found_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def find_leads_by_email_found(value: LeadProfilesPage, failure: Failure | None = None) -> Case[LeadProfilesPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(find_leads_by_email_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def find_leads_by_email_provider_rejected(value: LeadProfilesPage, failure: Failure | None = None) -> Case[LeadProfilesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(find_leads_by_email_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def find_leads_by_email_invalid_response(value: LeadProfilesPage, failure: Failure | None = None) -> Case[LeadProfilesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(find_leads_by_email_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def find_leads_by_email_defect(value: LeadProfilesPage, failure: Failure | None = None) -> Case[LeadProfilesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(find_leads_by_email_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def find_leads_by_email_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadProfilesPage]:
    return Case.retry(failure, after_seconds)

setattr(find_leads_by_email_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def find_leads_by_email_found_default() -> Case[LeadProfilesPage]:
    return Case.branch_result(FOUND, LeadProfilesPage(leads=(LeadProfile(id=318581, first_name='Sample', last_name='Lead'),), next_page_token=''))

setattr(find_leads_by_email_found_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def update_lead_updated(value: UpdatedLead, failure: Failure | None = None) -> Case[UpdatedLead]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_lead_updated, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def update_lead_not_found(value: UpdatedLead, failure: Failure | None = None) -> Case[UpdatedLead]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_lead_not_found, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def update_lead_provider_rejected(value: UpdatedLead, failure: Failure | None = None) -> Case[UpdatedLead]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_lead_provider_rejected, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def update_lead_invalid_response(value: UpdatedLead, failure: Failure | None = None) -> Case[UpdatedLead]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_lead_invalid_response, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def update_lead_defect(value: UpdatedLead, failure: Failure | None = None) -> Case[UpdatedLead]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_lead_defect, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def update_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedLead]:
    return Case.retry(failure, after_seconds)

setattr(update_lead_retry, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

def update_lead_updated_default() -> Case[UpdatedLead]:
    return Case.branch_result(UPDATED, UpdatedLead(id=318581, status='updated'))

setattr(update_lead_updated_default, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")


class Mock:

    def __init__(self, connection_name: str = "adobe-marketo") -> None:
        self.get_opportunity_by_external_id_script: Query[GetOpportunityByExternalIDInput, OpportunityProfile] = Query(GET_OPPORTUNITY_BY_EXTERNAL_ID_DEFINITION)
        self.get_opportunity_by_external_id_script.default(get_opportunity_by_external_id_found_default())
        self.create_opportunity_script: Mutation[CreateOpportunityInput, OpportunityWriteResult] = Mutation(CREATE_OPPORTUNITY_DEFINITION)
        self.create_opportunity_script.default(create_opportunity_created_default())
        self.upsert_opportunity_script: Mutation[UpsertOpportunityInput, OpportunityWriteResult] = Mutation(UPSERT_OPPORTUNITY_DEFINITION)
        self.upsert_opportunity_script.default(upsert_opportunity_synced_default())
        self.delete_opportunity_script: Mutation[DeleteOpportunityInput, DeletedOpportunity] = Mutation(DELETE_OPPORTUNITY_DEFINITION)
        self.delete_opportunity_script.default(delete_opportunity_deleted_default())
        self.get_company_by_external_id_script: Query[GetCompanyByExternalIDInput, CompanyProfile] = Query(GET_COMPANY_BY_EXTERNAL_ID_DEFINITION)
        self.get_company_by_external_id_script.default(get_company_by_external_id_found_default())
        self.create_company_script: Mutation[CreateCompanyInput, CompanyWriteResult] = Mutation(CREATE_COMPANY_DEFINITION)
        self.create_company_script.default(create_company_created_default())
        self.upsert_company_script: Mutation[UpsertCompanyInput, CompanyWriteResult] = Mutation(UPSERT_COMPANY_DEFINITION)
        self.upsert_company_script.default(upsert_company_synced_default())
        self.delete_company_script: Mutation[DeleteCompanyInput, DeletedCompany] = Mutation(DELETE_COMPANY_DEFINITION)
        self.delete_company_script.default(delete_company_deleted_default())
        self.get_activity_paging_token_script: Query[GetActivityPagingTokenInput, ActivityPagingToken] = Query(GET_ACTIVITY_PAGING_TOKEN_DEFINITION)
        self.get_activity_paging_token_script.default(get_activity_paging_token_found_default())
        self.list_activity_types_script: Query[ListActivityTypesInput, ActivityTypes] = Query(LIST_ACTIVITY_TYPES_DEFINITION)
        self.list_activity_types_script.default(list_activity_types_found_default())
        self.list_activities_script: Query[ListActivitiesInput, ActivityPage] = Query(LIST_ACTIVITIES_DEFINITION)
        self.list_activities_script.default(list_activities_found_default())
        self.create_lead_script: Mutation[CreateLeadInput, CreatedLead] = Mutation(CREATE_LEAD_DEFINITION)
        self.create_lead_script.default(create_lead_created_default())
        self.upsert_lead_by_email_script: Mutation[UpsertLeadByEmailInput, SyncedLead] = Mutation(UPSERT_LEAD_BY_EMAIL_DEFINITION)
        self.upsert_lead_by_email_script.default(upsert_lead_by_email_synced_default())
        self.get_lead_script: Query[GetLeadInput, LeadProfile] = Query(GET_LEAD_DEFINITION)
        self.get_lead_script.default(get_lead_found_default())
        self.find_leads_by_email_script: Query[FindLeadsByEmailInput, LeadProfilesPage] = Query(FIND_LEADS_BY_EMAIL_DEFINITION)
        self.find_leads_by_email_script.default(find_leads_by_email_found_default())
        self.update_lead_script: Mutation[UpdateLeadInput, UpdatedLead] = Mutation(UPDATE_LEAD_DEFINITION)
        self.update_lead_script.default(update_lead_updated_default())
        self._connection = new_connection_with_operations(
            get_opportunity_by_external_id=self.get_opportunity_by_external_id_script,
            create_opportunity=self.create_opportunity_script,
            upsert_opportunity=self.upsert_opportunity_script,
            delete_opportunity=self.delete_opportunity_script,
            get_company_by_external_id=self.get_company_by_external_id_script,
            create_company=self.create_company_script,
            upsert_company=self.upsert_company_script,
            delete_company=self.delete_company_script,
            get_activity_paging_token=self.get_activity_paging_token_script,
            list_activity_types=self.list_activity_types_script,
            list_activities=self.list_activities_script,
            create_lead=self.create_lead_script,
            upsert_lead_by_email=self.upsert_lead_by_email_script,
            get_lead=self.get_lead_script,
            find_leads_by_email=self.find_leads_by_email_script,
            update_lead=self.update_lead_script,
            reference=ConnectionRef(PROVIDER, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.adobe_marketo.adobe_marketomock")

__all__ = [
    "Mock",
    "get_opportunity_by_external_id_found",
    "get_opportunity_by_external_id_not_found",
    "get_opportunity_by_external_id_provider_rejected",
    "get_opportunity_by_external_id_invalid_response",
    "get_opportunity_by_external_id_defect",
    "get_opportunity_by_external_id_retry",
    "get_opportunity_by_external_id_found_default",
    "create_opportunity_created",
    "create_opportunity_already_exists",
    "create_opportunity_provider_rejected",
    "create_opportunity_uncertain",
    "create_opportunity_defect",
    "create_opportunity_retry",
    "create_opportunity_created_default",
    "upsert_opportunity_synced",
    "upsert_opportunity_provider_rejected",
    "upsert_opportunity_invalid_response",
    "upsert_opportunity_defect",
    "upsert_opportunity_retry",
    "upsert_opportunity_synced_default",
    "delete_opportunity_deleted",
    "delete_opportunity_provider_rejected",
    "delete_opportunity_invalid_response",
    "delete_opportunity_defect",
    "delete_opportunity_retry",
    "delete_opportunity_deleted_default",
    "get_company_by_external_id_found",
    "get_company_by_external_id_not_found",
    "get_company_by_external_id_provider_rejected",
    "get_company_by_external_id_invalid_response",
    "get_company_by_external_id_defect",
    "get_company_by_external_id_retry",
    "get_company_by_external_id_found_default",
    "create_company_created",
    "create_company_already_exists",
    "create_company_provider_rejected",
    "create_company_uncertain",
    "create_company_defect",
    "create_company_retry",
    "create_company_created_default",
    "upsert_company_synced",
    "upsert_company_provider_rejected",
    "upsert_company_invalid_response",
    "upsert_company_defect",
    "upsert_company_retry",
    "upsert_company_synced_default",
    "delete_company_deleted",
    "delete_company_provider_rejected",
    "delete_company_invalid_response",
    "delete_company_defect",
    "delete_company_retry",
    "delete_company_deleted_default",
    "get_activity_paging_token_found",
    "get_activity_paging_token_provider_rejected",
    "get_activity_paging_token_invalid_response",
    "get_activity_paging_token_defect",
    "get_activity_paging_token_retry",
    "get_activity_paging_token_found_default",
    "list_activity_types_found",
    "list_activity_types_provider_rejected",
    "list_activity_types_invalid_response",
    "list_activity_types_defect",
    "list_activity_types_retry",
    "list_activity_types_found_default",
    "list_activities_found",
    "list_activities_provider_rejected",
    "list_activities_invalid_response",
    "list_activities_defect",
    "list_activities_retry",
    "list_activities_found_default",
    "create_lead_created",
    "create_lead_already_exists",
    "create_lead_provider_rejected",
    "create_lead_uncertain",
    "create_lead_defect",
    "create_lead_retry",
    "create_lead_created_default",
    "upsert_lead_by_email_synced",
    "upsert_lead_by_email_provider_rejected",
    "upsert_lead_by_email_invalid_response",
    "upsert_lead_by_email_defect",
    "upsert_lead_by_email_retry",
    "upsert_lead_by_email_synced_default",
    "get_lead_found",
    "get_lead_not_found",
    "get_lead_provider_rejected",
    "get_lead_invalid_response",
    "get_lead_defect",
    "get_lead_retry",
    "get_lead_found_default",
    "find_leads_by_email_found",
    "find_leads_by_email_provider_rejected",
    "find_leads_by_email_invalid_response",
    "find_leads_by_email_defect",
    "find_leads_by_email_retry",
    "find_leads_by_email_found_default",
    "update_lead_updated",
    "update_lead_not_found",
    "update_lead_provider_rejected",
    "update_lead_invalid_response",
    "update_lead_defect",
    "update_lead_retry",
    "update_lead_updated_default",
]
