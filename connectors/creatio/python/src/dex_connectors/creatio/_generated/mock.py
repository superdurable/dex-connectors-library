# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccountSummary, AccountWriteOutput, AccountsPage, ActivitiesPage, ActivitySummary, ActivityWriteOutput, ContactSummary, ContactWriteOutput, ContactsPage, CreateAccountInput, CreateActivityInput, CreateContactInput, CreateLeadInput, CreateOpportunityInput, DeleteAccountInput, DeleteActivityInput, DeleteContactInput, DeleteLeadInput, DeleteOpportunityInput, GetAccountInput, GetActivityInput, GetContactInput, GetLeadInput, GetOpportunityInput, LeadSummary, LeadWriteOutput, LeadsPage, ListAccountsInput, ListActivitiesInput, ListContactsInput, ListLeadsInput, ListOpportunitiesInput, OpportunitiesPage, OpportunitySummary, OpportunityWriteOutput, UpdateAccountInput, UpdateActivityInput, UpdateContactInput, UpdateLeadInput, UpdateOpportunityInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_ACCOUNT_DEFINITION, CREATE_ACTIVITY_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, DEFECT, DELETED, DELETE_ACCOUNT_DEFINITION, DELETE_ACTIVITY_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_LEAD_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, FOUND, GET_ACCOUNT_DEFINITION, GET_ACTIVITY_DEFINITION, GET_CONTACT_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_ACTIVITIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_LEADS_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_ACCOUNT_DEFINITION, UPDATE_ACTIVITY_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_LEAD_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION

def get_lead_found(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_lead_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_lead_not_found(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_lead_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_lead_provider_rejected(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_lead_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def get_lead_invalid_response(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_lead_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def get_lead_defect(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_lead_defect, '__module__', "dex_connectors.creatio.creatiomock")

def get_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_lead_retry, '__module__', "dex_connectors.creatio.creatiomock")

def get_lead_found_default() -> Case[LeadSummary]:
    return Case.branch_result(FOUND, LeadSummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Lead'))

setattr(get_lead_found_default, '__module__', "dex_connectors.creatio.creatiomock")

def list_leads_listed(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_leads_listed, '__module__', "dex_connectors.creatio.creatiomock")

def list_leads_provider_rejected(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_leads_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def list_leads_invalid_response(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_leads_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def list_leads_defect(value: LeadsPage, failure: Failure | None = None) -> Case[LeadsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_leads_defect, '__module__', "dex_connectors.creatio.creatiomock")

def list_leads_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_leads_retry, '__module__', "dex_connectors.creatio.creatiomock")

def list_leads_listed_default() -> Case[LeadsPage]:
    return Case.branch_result(LISTED, LeadsPage(leads=(LeadSummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Lead'),)))

setattr(list_leads_listed_default, '__module__', "dex_connectors.creatio.creatiomock")

def create_lead_created(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_lead_created, '__module__', "dex_connectors.creatio.creatiomock")

def create_lead_provider_rejected(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_lead_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def create_lead_uncertain(value: LeadSummary, failure: Failure) -> Case[LeadSummary]:
    return Case.uncertain(value, failure)

setattr(create_lead_uncertain, '__module__', "dex_connectors.creatio.creatiomock")

def create_lead_defect(value: LeadSummary, failure: Failure | None = None) -> Case[LeadSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_lead_defect, '__module__', "dex_connectors.creatio.creatiomock")

def create_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_lead_retry, '__module__', "dex_connectors.creatio.creatiomock")

def create_lead_created_default() -> Case[LeadSummary]:
    return Case.branch_result(CREATED, LeadSummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Lead'))

setattr(create_lead_created_default, '__module__', "dex_connectors.creatio.creatiomock")

def update_lead_updated(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_lead_updated, '__module__', "dex_connectors.creatio.creatiomock")

def update_lead_not_found(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_lead_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def update_lead_provider_rejected(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_lead_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def update_lead_defect(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_lead_defect, '__module__', "dex_connectors.creatio.creatiomock")

def update_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_lead_retry, '__module__', "dex_connectors.creatio.creatiomock")

def update_lead_updated_default() -> Case[LeadWriteOutput]:
    return Case.branch_result(UPDATED, LeadWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(update_lead_updated_default, '__module__', "dex_connectors.creatio.creatiomock")

def delete_lead_deleted(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_lead_deleted, '__module__', "dex_connectors.creatio.creatiomock")

def delete_lead_not_found(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_lead_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def delete_lead_provider_rejected(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_lead_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def delete_lead_defect(value: LeadWriteOutput, failure: Failure | None = None) -> Case[LeadWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_lead_defect, '__module__', "dex_connectors.creatio.creatiomock")

def delete_lead_retry(failure: Failure, after_seconds: float = 0) -> Case[LeadWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_lead_retry, '__module__', "dex_connectors.creatio.creatiomock")

def delete_lead_deleted_default() -> Case[LeadWriteOutput]:
    return Case.branch_result(DELETED, LeadWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(delete_lead_deleted_default, '__module__', "dex_connectors.creatio.creatiomock")

def get_account_found(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_account_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_account_not_found(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_account_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_account_provider_rejected(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_account_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def get_account_invalid_response(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_account_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def get_account_defect(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_account_defect, '__module__', "dex_connectors.creatio.creatiomock")

def get_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_account_retry, '__module__', "dex_connectors.creatio.creatiomock")

def get_account_found_default() -> Case[AccountSummary]:
    return Case.branch_result(FOUND, AccountSummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Company'))

setattr(get_account_found_default, '__module__', "dex_connectors.creatio.creatiomock")

def list_accounts_listed(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.creatio.creatiomock")

def list_accounts_provider_rejected(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def list_accounts_invalid_response(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def list_accounts_defect(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.creatio.creatiomock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.creatio.creatiomock")

def list_accounts_listed_default() -> Case[AccountsPage]:
    return Case.branch_result(LISTED, AccountsPage(accounts=(AccountSummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Company'),)))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.creatio.creatiomock")

def create_account_created(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_account_created, '__module__', "dex_connectors.creatio.creatiomock")

def create_account_provider_rejected(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_account_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def create_account_uncertain(value: AccountSummary, failure: Failure) -> Case[AccountSummary]:
    return Case.uncertain(value, failure)

setattr(create_account_uncertain, '__module__', "dex_connectors.creatio.creatiomock")

def create_account_defect(value: AccountSummary, failure: Failure | None = None) -> Case[AccountSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_account_defect, '__module__', "dex_connectors.creatio.creatiomock")

def create_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_account_retry, '__module__', "dex_connectors.creatio.creatiomock")

def create_account_created_default() -> Case[AccountSummary]:
    return Case.branch_result(CREATED, AccountSummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Company'))

setattr(create_account_created_default, '__module__', "dex_connectors.creatio.creatiomock")

def update_account_updated(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_account_updated, '__module__', "dex_connectors.creatio.creatiomock")

def update_account_not_found(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_account_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def update_account_provider_rejected(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_account_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def update_account_defect(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_account_defect, '__module__', "dex_connectors.creatio.creatiomock")

def update_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_account_retry, '__module__', "dex_connectors.creatio.creatiomock")

def update_account_updated_default() -> Case[AccountWriteOutput]:
    return Case.branch_result(UPDATED, AccountWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(update_account_updated_default, '__module__', "dex_connectors.creatio.creatiomock")

def delete_account_deleted(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_account_deleted, '__module__', "dex_connectors.creatio.creatiomock")

def delete_account_not_found(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_account_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def delete_account_provider_rejected(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_account_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def delete_account_defect(value: AccountWriteOutput, failure: Failure | None = None) -> Case[AccountWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_account_defect, '__module__', "dex_connectors.creatio.creatiomock")

def delete_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_account_retry, '__module__', "dex_connectors.creatio.creatiomock")

def delete_account_deleted_default() -> Case[AccountWriteOutput]:
    return Case.branch_result(DELETED, AccountWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(delete_account_deleted_default, '__module__', "dex_connectors.creatio.creatiomock")

def get_opportunity_found(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_opportunity_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_opportunity_not_found(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_opportunity_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_opportunity_provider_rejected(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_opportunity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def get_opportunity_invalid_response(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_opportunity_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def get_opportunity_defect(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_opportunity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def get_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunitySummary]:
    return Case.retry(failure, after_seconds)

setattr(get_opportunity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def get_opportunity_found_default() -> Case[OpportunitySummary]:
    return Case.branch_result(FOUND, OpportunitySummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Opportunity'))

setattr(get_opportunity_found_default, '__module__', "dex_connectors.creatio.creatiomock")

def list_opportunities_listed(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_opportunities_listed, '__module__', "dex_connectors.creatio.creatiomock")

def list_opportunities_provider_rejected(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_opportunities_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def list_opportunities_invalid_response(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_opportunities_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def list_opportunities_defect(value: OpportunitiesPage, failure: Failure | None = None) -> Case[OpportunitiesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_opportunities_defect, '__module__', "dex_connectors.creatio.creatiomock")

def list_opportunities_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunitiesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_opportunities_retry, '__module__', "dex_connectors.creatio.creatiomock")

def list_opportunities_listed_default() -> Case[OpportunitiesPage]:
    return Case.branch_result(LISTED, OpportunitiesPage(opportunities=(OpportunitySummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Opportunity'),)))

setattr(list_opportunities_listed_default, '__module__', "dex_connectors.creatio.creatiomock")

def create_opportunity_created(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_opportunity_created, '__module__', "dex_connectors.creatio.creatiomock")

def create_opportunity_provider_rejected(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_opportunity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def create_opportunity_uncertain(value: OpportunitySummary, failure: Failure) -> Case[OpportunitySummary]:
    return Case.uncertain(value, failure)

setattr(create_opportunity_uncertain, '__module__', "dex_connectors.creatio.creatiomock")

def create_opportunity_defect(value: OpportunitySummary, failure: Failure | None = None) -> Case[OpportunitySummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_opportunity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def create_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunitySummary]:
    return Case.retry(failure, after_seconds)

setattr(create_opportunity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def create_opportunity_created_default() -> Case[OpportunitySummary]:
    return Case.branch_result(CREATED, OpportunitySummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', name='Example Opportunity'))

setattr(create_opportunity_created_default, '__module__', "dex_connectors.creatio.creatiomock")

def update_opportunity_updated(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_opportunity_updated, '__module__', "dex_connectors.creatio.creatiomock")

def update_opportunity_not_found(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_opportunity_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def update_opportunity_provider_rejected(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_opportunity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def update_opportunity_defect(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_opportunity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def update_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_opportunity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def update_opportunity_updated_default() -> Case[OpportunityWriteOutput]:
    return Case.branch_result(UPDATED, OpportunityWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(update_opportunity_updated_default, '__module__', "dex_connectors.creatio.creatiomock")

def delete_opportunity_deleted(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_opportunity_deleted, '__module__', "dex_connectors.creatio.creatiomock")

def delete_opportunity_not_found(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_opportunity_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def delete_opportunity_provider_rejected(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_opportunity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def delete_opportunity_defect(value: OpportunityWriteOutput, failure: Failure | None = None) -> Case[OpportunityWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_opportunity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def delete_opportunity_retry(failure: Failure, after_seconds: float = 0) -> Case[OpportunityWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_opportunity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def delete_opportunity_deleted_default() -> Case[OpportunityWriteOutput]:
    return Case.branch_result(DELETED, OpportunityWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(delete_opportunity_deleted_default, '__module__', "dex_connectors.creatio.creatiomock")

def get_activity_found(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_activity_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_activity_not_found(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_activity_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_activity_provider_rejected(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_activity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def get_activity_invalid_response(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_activity_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def get_activity_defect(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_activity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def get_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivitySummary]:
    return Case.retry(failure, after_seconds)

setattr(get_activity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def get_activity_found_default() -> Case[ActivitySummary]:
    return Case.branch_result(FOUND, ActivitySummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', title='Example activity'))

setattr(get_activity_found_default, '__module__', "dex_connectors.creatio.creatiomock")

def list_activities_listed(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_activities_listed, '__module__', "dex_connectors.creatio.creatiomock")

def list_activities_provider_rejected(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_activities_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def list_activities_invalid_response(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_activities_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def list_activities_defect(value: ActivitiesPage, failure: Failure | None = None) -> Case[ActivitiesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_activities_defect, '__module__', "dex_connectors.creatio.creatiomock")

def list_activities_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivitiesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_activities_retry, '__module__', "dex_connectors.creatio.creatiomock")

def list_activities_listed_default() -> Case[ActivitiesPage]:
    return Case.branch_result(LISTED, ActivitiesPage(activities=(ActivitySummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', title='Example activity'),)))

setattr(list_activities_listed_default, '__module__', "dex_connectors.creatio.creatiomock")

def create_activity_created(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_activity_created, '__module__', "dex_connectors.creatio.creatiomock")

def create_activity_provider_rejected(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_activity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def create_activity_uncertain(value: ActivitySummary, failure: Failure) -> Case[ActivitySummary]:
    return Case.uncertain(value, failure)

setattr(create_activity_uncertain, '__module__', "dex_connectors.creatio.creatiomock")

def create_activity_defect(value: ActivitySummary, failure: Failure | None = None) -> Case[ActivitySummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_activity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def create_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivitySummary]:
    return Case.retry(failure, after_seconds)

setattr(create_activity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def create_activity_created_default() -> Case[ActivitySummary]:
    return Case.branch_result(CREATED, ActivitySummary(id='59f2ffca-b4ae-4545-82e6-58830db5077b', title='Example activity'))

setattr(create_activity_created_default, '__module__', "dex_connectors.creatio.creatiomock")

def update_activity_updated(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_activity_updated, '__module__', "dex_connectors.creatio.creatiomock")

def update_activity_not_found(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_activity_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def update_activity_provider_rejected(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_activity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def update_activity_defect(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_activity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def update_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivityWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_activity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def update_activity_updated_default() -> Case[ActivityWriteOutput]:
    return Case.branch_result(UPDATED, ActivityWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(update_activity_updated_default, '__module__', "dex_connectors.creatio.creatiomock")

def delete_activity_deleted(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_activity_deleted, '__module__', "dex_connectors.creatio.creatiomock")

def delete_activity_not_found(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_activity_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def delete_activity_provider_rejected(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_activity_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def delete_activity_defect(value: ActivityWriteOutput, failure: Failure | None = None) -> Case[ActivityWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_activity_defect, '__module__', "dex_connectors.creatio.creatiomock")

def delete_activity_retry(failure: Failure, after_seconds: float = 0) -> Case[ActivityWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_activity_retry, '__module__', "dex_connectors.creatio.creatiomock")

def delete_activity_deleted_default() -> Case[ActivityWriteOutput]:
    return Case.branch_result(DELETED, ActivityWriteOutput(id='59f2ffca-b4ae-4545-82e6-58830db5077b'))

setattr(delete_activity_deleted_default, '__module__', "dex_connectors.creatio.creatiomock")

def get_contact_found(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_contact_not_found(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def get_contact_provider_rejected(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def get_contact_invalid_response(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def get_contact_defect(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.creatio.creatiomock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.creatio.creatiomock")

def get_contact_found_default() -> Case[ContactSummary]:
    return Case.branch_result(FOUND, ContactSummary(id='90a68db5-cb3a-4f64-bb60-c0a934ee7600', name='Ada Lovelace', email='ada@example.com'))

setattr(get_contact_found_default, '__module__', "dex_connectors.creatio.creatiomock")

def list_contacts_listed(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.creatio.creatiomock")

def list_contacts_provider_rejected(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def list_contacts_invalid_response(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.creatio.creatiomock")

def list_contacts_defect(value: ContactsPage, failure: Failure | None = None) -> Case[ContactsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.creatio.creatiomock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.creatio.creatiomock")

def list_contacts_listed_default() -> Case[ContactsPage]:
    return Case.branch_result(LISTED, ContactsPage(contacts=(ContactSummary(id='90a68db5-cb3a-4f64-bb60-c0a934ee7600', name='Ada Lovelace', email='ada@example.com'),)))

setattr(list_contacts_listed_default, '__module__', "dex_connectors.creatio.creatiomock")

def create_contact_created(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.creatio.creatiomock")

def create_contact_provider_rejected(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def create_contact_uncertain(value: ContactSummary, failure: Failure) -> Case[ContactSummary]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.creatio.creatiomock")

def create_contact_defect(value: ContactSummary, failure: Failure | None = None) -> Case[ContactSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.creatio.creatiomock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.creatio.creatiomock")

def create_contact_created_default() -> Case[ContactSummary]:
    return Case.branch_result(CREATED, ContactSummary(id='90a68db5-cb3a-4f64-bb60-c0a934ee7600', name='Ada Lovelace', email='ada@example.com'))

setattr(create_contact_created_default, '__module__', "dex_connectors.creatio.creatiomock")

def update_contact_updated(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.creatio.creatiomock")

def update_contact_not_found(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def update_contact_provider_rejected(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def update_contact_defect(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.creatio.creatiomock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.creatio.creatiomock")

def update_contact_updated_default() -> Case[ContactWriteOutput]:
    return Case.branch_result(UPDATED, ContactWriteOutput(id='90a68db5-cb3a-4f64-bb60-c0a934ee7600'))

setattr(update_contact_updated_default, '__module__', "dex_connectors.creatio.creatiomock")

def delete_contact_deleted(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.creatio.creatiomock")

def delete_contact_not_found(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.creatio.creatiomock")

def delete_contact_provider_rejected(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.creatio.creatiomock")

def delete_contact_defect(value: ContactWriteOutput, failure: Failure | None = None) -> Case[ContactWriteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.creatio.creatiomock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactWriteOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.creatio.creatiomock")

def delete_contact_deleted_default() -> Case[ContactWriteOutput]:
    return Case.branch_result(DELETED, ContactWriteOutput(id='90a68db5-cb3a-4f64-bb60-c0a934ee7600'))

setattr(delete_contact_deleted_default, '__module__', "dex_connectors.creatio.creatiomock")


class Mock:

    def __init__(self, connection_name: str = "creatio") -> None:
        self.get_lead_script: Query[GetLeadInput, LeadSummary] = Query(GET_LEAD_DEFINITION)
        self.get_lead_script.default(get_lead_found_default())
        self.list_leads_script: Query[ListLeadsInput, LeadsPage] = Query(LIST_LEADS_DEFINITION)
        self.list_leads_script.default(list_leads_listed_default())
        self.create_lead_script: Mutation[CreateLeadInput, LeadSummary] = Mutation(CREATE_LEAD_DEFINITION)
        self.create_lead_script.default(create_lead_created_default())
        self.update_lead_script: Mutation[UpdateLeadInput, LeadWriteOutput] = Mutation(UPDATE_LEAD_DEFINITION)
        self.update_lead_script.default(update_lead_updated_default())
        self.delete_lead_script: Mutation[DeleteLeadInput, LeadWriteOutput] = Mutation(DELETE_LEAD_DEFINITION)
        self.delete_lead_script.default(delete_lead_deleted_default())
        self.get_account_script: Query[GetAccountInput, AccountSummary] = Query(GET_ACCOUNT_DEFINITION)
        self.get_account_script.default(get_account_found_default())
        self.list_accounts_script: Query[ListAccountsInput, AccountsPage] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.create_account_script: Mutation[CreateAccountInput, AccountSummary] = Mutation(CREATE_ACCOUNT_DEFINITION)
        self.create_account_script.default(create_account_created_default())
        self.update_account_script: Mutation[UpdateAccountInput, AccountWriteOutput] = Mutation(UPDATE_ACCOUNT_DEFINITION)
        self.update_account_script.default(update_account_updated_default())
        self.delete_account_script: Mutation[DeleteAccountInput, AccountWriteOutput] = Mutation(DELETE_ACCOUNT_DEFINITION)
        self.delete_account_script.default(delete_account_deleted_default())
        self.get_opportunity_script: Query[GetOpportunityInput, OpportunitySummary] = Query(GET_OPPORTUNITY_DEFINITION)
        self.get_opportunity_script.default(get_opportunity_found_default())
        self.list_opportunities_script: Query[ListOpportunitiesInput, OpportunitiesPage] = Query(LIST_OPPORTUNITIES_DEFINITION)
        self.list_opportunities_script.default(list_opportunities_listed_default())
        self.create_opportunity_script: Mutation[CreateOpportunityInput, OpportunitySummary] = Mutation(CREATE_OPPORTUNITY_DEFINITION)
        self.create_opportunity_script.default(create_opportunity_created_default())
        self.update_opportunity_script: Mutation[UpdateOpportunityInput, OpportunityWriteOutput] = Mutation(UPDATE_OPPORTUNITY_DEFINITION)
        self.update_opportunity_script.default(update_opportunity_updated_default())
        self.delete_opportunity_script: Mutation[DeleteOpportunityInput, OpportunityWriteOutput] = Mutation(DELETE_OPPORTUNITY_DEFINITION)
        self.delete_opportunity_script.default(delete_opportunity_deleted_default())
        self.get_activity_script: Query[GetActivityInput, ActivitySummary] = Query(GET_ACTIVITY_DEFINITION)
        self.get_activity_script.default(get_activity_found_default())
        self.list_activities_script: Query[ListActivitiesInput, ActivitiesPage] = Query(LIST_ACTIVITIES_DEFINITION)
        self.list_activities_script.default(list_activities_listed_default())
        self.create_activity_script: Mutation[CreateActivityInput, ActivitySummary] = Mutation(CREATE_ACTIVITY_DEFINITION)
        self.create_activity_script.default(create_activity_created_default())
        self.update_activity_script: Mutation[UpdateActivityInput, ActivityWriteOutput] = Mutation(UPDATE_ACTIVITY_DEFINITION)
        self.update_activity_script.default(update_activity_updated_default())
        self.delete_activity_script: Mutation[DeleteActivityInput, ActivityWriteOutput] = Mutation(DELETE_ACTIVITY_DEFINITION)
        self.delete_activity_script.default(delete_activity_deleted_default())
        self.get_contact_script: Query[GetContactInput, ContactSummary] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_found_default())
        self.list_contacts_script: Query[ListContactsInput, ContactsPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_listed_default())
        self.create_contact_script: Mutation[CreateContactInput, ContactSummary] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_created_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactWriteOutput] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_updated_default())
        self.delete_contact_script: Mutation[DeleteContactInput, ContactWriteOutput] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_deleted_default())
        self._connection = new_connection_with_operations(
            get_lead=self.get_lead_script,
            list_leads=self.list_leads_script,
            create_lead=self.create_lead_script,
            update_lead=self.update_lead_script,
            delete_lead=self.delete_lead_script,
            get_account=self.get_account_script,
            list_accounts=self.list_accounts_script,
            create_account=self.create_account_script,
            update_account=self.update_account_script,
            delete_account=self.delete_account_script,
            get_opportunity=self.get_opportunity_script,
            list_opportunities=self.list_opportunities_script,
            create_opportunity=self.create_opportunity_script,
            update_opportunity=self.update_opportunity_script,
            delete_opportunity=self.delete_opportunity_script,
            get_activity=self.get_activity_script,
            list_activities=self.list_activities_script,
            create_activity=self.create_activity_script,
            update_activity=self.update_activity_script,
            delete_activity=self.delete_activity_script,
            get_contact=self.get_contact_script,
            list_contacts=self.list_contacts_script,
            create_contact=self.create_contact_script,
            update_contact=self.update_contact_script,
            delete_contact=self.delete_contact_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.creatio.creatiomock")

__all__ = [
    "Mock",
    "get_lead_found",
    "get_lead_not_found",
    "get_lead_provider_rejected",
    "get_lead_invalid_response",
    "get_lead_defect",
    "get_lead_retry",
    "get_lead_found_default",
    "list_leads_listed",
    "list_leads_provider_rejected",
    "list_leads_invalid_response",
    "list_leads_defect",
    "list_leads_retry",
    "list_leads_listed_default",
    "create_lead_created",
    "create_lead_provider_rejected",
    "create_lead_uncertain",
    "create_lead_defect",
    "create_lead_retry",
    "create_lead_created_default",
    "update_lead_updated",
    "update_lead_not_found",
    "update_lead_provider_rejected",
    "update_lead_defect",
    "update_lead_retry",
    "update_lead_updated_default",
    "delete_lead_deleted",
    "delete_lead_not_found",
    "delete_lead_provider_rejected",
    "delete_lead_defect",
    "delete_lead_retry",
    "delete_lead_deleted_default",
    "get_account_found",
    "get_account_not_found",
    "get_account_provider_rejected",
    "get_account_invalid_response",
    "get_account_defect",
    "get_account_retry",
    "get_account_found_default",
    "list_accounts_listed",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "create_account_created",
    "create_account_provider_rejected",
    "create_account_uncertain",
    "create_account_defect",
    "create_account_retry",
    "create_account_created_default",
    "update_account_updated",
    "update_account_not_found",
    "update_account_provider_rejected",
    "update_account_defect",
    "update_account_retry",
    "update_account_updated_default",
    "delete_account_deleted",
    "delete_account_not_found",
    "delete_account_provider_rejected",
    "delete_account_defect",
    "delete_account_retry",
    "delete_account_deleted_default",
    "get_opportunity_found",
    "get_opportunity_not_found",
    "get_opportunity_provider_rejected",
    "get_opportunity_invalid_response",
    "get_opportunity_defect",
    "get_opportunity_retry",
    "get_opportunity_found_default",
    "list_opportunities_listed",
    "list_opportunities_provider_rejected",
    "list_opportunities_invalid_response",
    "list_opportunities_defect",
    "list_opportunities_retry",
    "list_opportunities_listed_default",
    "create_opportunity_created",
    "create_opportunity_provider_rejected",
    "create_opportunity_uncertain",
    "create_opportunity_defect",
    "create_opportunity_retry",
    "create_opportunity_created_default",
    "update_opportunity_updated",
    "update_opportunity_not_found",
    "update_opportunity_provider_rejected",
    "update_opportunity_defect",
    "update_opportunity_retry",
    "update_opportunity_updated_default",
    "delete_opportunity_deleted",
    "delete_opportunity_not_found",
    "delete_opportunity_provider_rejected",
    "delete_opportunity_defect",
    "delete_opportunity_retry",
    "delete_opportunity_deleted_default",
    "get_activity_found",
    "get_activity_not_found",
    "get_activity_provider_rejected",
    "get_activity_invalid_response",
    "get_activity_defect",
    "get_activity_retry",
    "get_activity_found_default",
    "list_activities_listed",
    "list_activities_provider_rejected",
    "list_activities_invalid_response",
    "list_activities_defect",
    "list_activities_retry",
    "list_activities_listed_default",
    "create_activity_created",
    "create_activity_provider_rejected",
    "create_activity_uncertain",
    "create_activity_defect",
    "create_activity_retry",
    "create_activity_created_default",
    "update_activity_updated",
    "update_activity_not_found",
    "update_activity_provider_rejected",
    "update_activity_defect",
    "update_activity_retry",
    "update_activity_updated_default",
    "delete_activity_deleted",
    "delete_activity_not_found",
    "delete_activity_provider_rejected",
    "delete_activity_defect",
    "delete_activity_retry",
    "delete_activity_deleted_default",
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
    "create_contact_created",
    "create_contact_provider_rejected",
    "create_contact_uncertain",
    "create_contact_defect",
    "create_contact_retry",
    "create_contact_created_default",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_updated_default",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_deleted_default",
]
