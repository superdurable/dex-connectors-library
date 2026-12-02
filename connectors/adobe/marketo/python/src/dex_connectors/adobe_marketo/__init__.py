# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Marketo lead Queries for Dex Flows."""

from .client import Client, Config, Credentials, GetLeadOperation
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import ActivityMetadata as ActivityMetadata
from .models import ActivityPage as ActivityPage
from .models import ActivityPagingToken as ActivityPagingToken
from .models import ActivityType as ActivityType
from .models import ActivityTypes as ActivityTypes
from .models import CompanyProfile as CompanyProfile
from .models import CompanyWriteResult as CompanyWriteResult
from .models import CreateCompanyInput as CreateCompanyInput
from .models import CreatedLead as CreatedLead
from .models import CreateLeadInput as CreateLeadInput
from .models import CreateOpportunityInput as CreateOpportunityInput
from .models import DeleteCompanyInput as DeleteCompanyInput
from .models import DeletedCompany as DeletedCompany
from .models import DeletedOpportunity as DeletedOpportunity
from .models import DeleteOpportunityInput as DeleteOpportunityInput
from .models import FindLeadsByEmailInput as FindLeadsByEmailInput
from .models import GetActivityPagingTokenInput as GetActivityPagingTokenInput
from .models import GetCompanyByExternalIDInput as GetCompanyByExternalIDInput
from .models import GetLeadInput, LeadProfile
from .models import GetOpportunityByExternalIDInput as GetOpportunityByExternalIDInput
from .models import LeadProfilesPage as LeadProfilesPage
from .models import ListActivitiesInput as ListActivitiesInput
from .models import ListActivityTypesInput as ListActivityTypesInput
from .models import OpportunityProfile as OpportunityProfile
from .models import OpportunityWriteResult as OpportunityWriteResult
from .models import SyncedLead as SyncedLead
from .models import UpdatedLead as UpdatedLead
from .models import UpdateLeadInput as UpdateLeadInput
from .models import UpsertCompanyInput as UpsertCompanyInput
from .models import UpsertLeadByEmailInput as UpsertLeadByEmailInput
from .models import UpsertOpportunityInput as UpsertOpportunityInput
from .steps import new_create_company_step as new_create_company_step
from .steps import new_create_lead_step as new_create_lead_step
from .steps import new_create_opportunity_step as new_create_opportunity_step
from .steps import new_delete_company_step as new_delete_company_step
from .steps import new_delete_opportunity_step as new_delete_opportunity_step
from .steps import new_find_leads_by_email_step as new_find_leads_by_email_step
from .steps import new_get_activity_paging_token_step as new_get_activity_paging_token_step
from .steps import new_get_company_by_external_id_step as new_get_company_by_external_id_step
from .steps import new_get_lead_step
from .steps import new_get_opportunity_by_external_id_step as new_get_opportunity_by_external_id_step
from .steps import new_list_activities_step as new_list_activities_step
from .steps import new_list_activity_types_step as new_list_activity_types_step
from .steps import new_update_lead_step as new_update_lead_step
from .steps import new_upsert_company_step as new_upsert_company_step
from .steps import new_upsert_lead_by_email_step as new_upsert_lead_by_email_step
from .steps import new_upsert_opportunity_step as new_upsert_opportunity_step

__all__ = [
    "LeadProfile",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetLeadInput",
    "GetLeadOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_lead_step",
    "new_project_connection",
    "ActivityMetadata",
    "ActivityPage",
    "ActivityPagingToken",
    "ActivityType",
    "ActivityTypes",
    "CompanyProfile",
    "CompanyWriteResult",
    "CreateCompanyInput",
    "CreateLeadInput",
    "CreateOpportunityInput",
    "CreatedLead",
    "DeleteCompanyInput",
    "DeleteOpportunityInput",
    "DeletedCompany",
    "DeletedOpportunity",
    "FindLeadsByEmailInput",
    "GetActivityPagingTokenInput",
    "GetCompanyByExternalIDInput",
    "GetOpportunityByExternalIDInput",
    "LeadProfilesPage",
    "ListActivitiesInput",
    "ListActivityTypesInput",
    "OpportunityProfile",
    "OpportunityWriteResult",
    "SyncedLead",
    "UpdateLeadInput",
    "UpdatedLead",
    "UpsertCompanyInput",
    "UpsertLeadByEmailInput",
    "UpsertOpportunityInput",
    "new_get_opportunity_by_external_id_step",
    "new_create_opportunity_step",
    "new_upsert_opportunity_step",
    "new_delete_opportunity_step",
    "new_get_company_by_external_id_step",
    "new_create_company_step",
    "new_upsert_company_step",
    "new_delete_company_step",
    "new_get_activity_paging_token_step",
    "new_list_activity_types_step",
    "new_list_activities_step",
    "new_create_lead_step",
    "new_upsert_lead_by_email_step",
    "new_find_leads_by_email_step",
    "new_update_lead_step",
]
