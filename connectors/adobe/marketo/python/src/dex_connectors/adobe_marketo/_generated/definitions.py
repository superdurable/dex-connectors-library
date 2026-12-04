# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "adobe-marketo"
PROVIDER = "adobe"
GET_OPPORTUNITY_BY_EXTERNAL_ID_OPERATION_ID = "getOpportunityByExternalID"
CREATE_OPPORTUNITY_OPERATION_ID = "createOpportunity"
UPSERT_OPPORTUNITY_OPERATION_ID = "upsertOpportunity"
DELETE_OPPORTUNITY_OPERATION_ID = "deleteOpportunity"
GET_COMPANY_BY_EXTERNAL_ID_OPERATION_ID = "getCompanyByExternalID"
CREATE_COMPANY_OPERATION_ID = "createCompany"
UPSERT_COMPANY_OPERATION_ID = "upsertCompany"
DELETE_COMPANY_OPERATION_ID = "deleteCompany"
GET_ACTIVITY_PAGING_TOKEN_OPERATION_ID = "getActivityPagingToken"
LIST_ACTIVITY_TYPES_OPERATION_ID = "listActivityTypes"
LIST_ACTIVITIES_OPERATION_ID = "listActivities"
CREATE_LEAD_OPERATION_ID = "createLead"
UPSERT_LEAD_BY_EMAIL_OPERATION_ID = "upsertLeadByEmail"
GET_LEAD_OPERATION_ID = "getLead"
FIND_LEADS_BY_EMAIL_OPERATION_ID = "findLeadsByEmail"
UPDATE_LEAD_OPERATION_ID = "updateLead"
ALREADY_EXISTS = "alreadyExists"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SYNCED = "synced"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_OPPORTUNITY_BY_EXTERNAL_ID_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OPPORTUNITY_BY_EXTERNAL_ID_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Marketo returned the opportunity.", False),
        BranchDefinition(NOT_FOUND, "Marketo found no matching opportunity.", True),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the opportunity lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed opportunity JSON.", True),
        BranchDefinition(DEFECT, "The external opportunity ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Marketo created the opportunity.", False),
        BranchDefinition(ALREADY_EXISTS, "An opportunity already uses the external ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Marketo conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "A prior create may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The external opportunity ID or name is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPSERT_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(SYNCED, "Marketo created or updated the opportunity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the upsert.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed opportunity JSON.", True),
        BranchDefinition(DEFECT, "The external opportunity ID or name is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The opportunity is absent after the call.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected deletion, including existing opportunity roles.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed deletion JSON.", True),
        BranchDefinition(DEFECT, "The external opportunity ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_COMPANY_BY_EXTERNAL_ID_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COMPANY_BY_EXTERNAL_ID_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Marketo returned the company.", False),
        BranchDefinition(NOT_FOUND, "Marketo found no matching company.", True),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the company lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed company JSON.", True),
        BranchDefinition(DEFECT, "The external company ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_COMPANY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_COMPANY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Marketo created the company.", False),
        BranchDefinition(ALREADY_EXISTS, "A company already uses the external ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Marketo conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "A prior create may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The external company ID or name is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPSERT_COMPANY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_COMPANY_OPERATION_ID),
    (
        BranchDefinition(SYNCED, "Marketo created or updated the company.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the upsert.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed company JSON.", True),
        BranchDefinition(DEFECT, "The external company ID or name is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_COMPANY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_COMPANY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The company is absent after the call.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed deletion JSON.", True),
        BranchDefinition(DEFECT, "The external company ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_ACTIVITY_PAGING_TOKEN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACTIVITY_PAGING_TOKEN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Marketo returned an activity cursor.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the date or activity permission.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed activity cursor JSON.", True),
        BranchDefinition(DEFECT, "The date and time is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACTIVITY_TYPES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACTIVITY_TYPES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Marketo returned activity types.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the activity type request.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed activity type JSON.", True),
        BranchDefinition(DEFECT, "The connection configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACTIVITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACTIVITIES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Marketo returned an activity page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo rejected the cursor or activity type IDs.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed activity JSON.", True),
        BranchDefinition(DEFECT, "The cursor or activity type IDs are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Marketo created the lead.", False),
        BranchDefinition(ALREADY_EXISTS, "Marketo found an existing lead for this email.", True),
        BranchDefinition(PROVIDER_REJECTED, "Marketo conclusively rejected the create request.", True),
        BranchDefinition(UNCERTAIN, "A previous create may have succeeded but cannot be confirmed at the send cap.", True),
        BranchDefinition(DEFECT, "Local email or name fields are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPSERT_LEAD_BY_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_LEAD_BY_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SYNCED, "Marketo created or updated the lead.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo conclusively rejected the upsert or found multiple matches.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local email or name fields are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_LEAD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LEAD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Marketo returned the selected lead.", False),
        BranchDefinition(NOT_FOUND, "Marketo returned no lead for the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Marketo conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

FIND_LEADS_BY_EMAIL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, FIND_LEADS_BY_EMAIL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Marketo returned the matching lead page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Marketo conclusively rejected the filter.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local email or connection configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Marketo updated the selected lead.", False),
        BranchDefinition(NOT_FOUND, "Marketo found no lead for the ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Marketo conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Marketo returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local ID, name fields, or connection configuration is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
