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

CONNECTOR_ID = "creatio"
PROVIDER = "creatio"
GET_LEAD_OPERATION_ID = "getLead"
LIST_LEADS_OPERATION_ID = "listLeads"
CREATE_LEAD_OPERATION_ID = "createLead"
UPDATE_LEAD_OPERATION_ID = "updateLead"
DELETE_LEAD_OPERATION_ID = "deleteLead"
GET_ACCOUNT_OPERATION_ID = "getAccount"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
CREATE_ACCOUNT_OPERATION_ID = "createAccount"
UPDATE_ACCOUNT_OPERATION_ID = "updateAccount"
DELETE_ACCOUNT_OPERATION_ID = "deleteAccount"
GET_OPPORTUNITY_OPERATION_ID = "getOpportunity"
LIST_OPPORTUNITIES_OPERATION_ID = "listOpportunities"
CREATE_OPPORTUNITY_OPERATION_ID = "createOpportunity"
UPDATE_OPPORTUNITY_OPERATION_ID = "updateOpportunity"
DELETE_OPPORTUNITY_OPERATION_ID = "deleteOpportunity"
GET_ACTIVITY_OPERATION_ID = "getActivity"
LIST_ACTIVITIES_OPERATION_ID = "listActivities"
CREATE_ACTIVITY_OPERATION_ID = "createActivity"
UPDATE_ACTIVITY_OPERATION_ID = "updateActivity"
DELETE_ACTIVITY_OPERATION_ID = "deleteActivity"
GET_CONTACT_OPERATION_ID = "getContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
CREATE_CONTACT_OPERATION_ID = "createContact"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_LEAD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LEAD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Creatio returned the selected lead.", False),
        BranchDefinition(NOT_FOUND, "Creatio returned no accessible lead for this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned malformed or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LEADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LEADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Creatio returned an lead page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the lead list.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned invalid or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Creatio created the lead.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Creatio updated the lead.", False),
        BranchDefinition(NOT_FOUND, "No accessible lead has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the update.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_LEAD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Creatio deleted the lead.", False),
        BranchDefinition(NOT_FOUND, "No accessible lead has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_ACCOUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Creatio returned the selected account.", False),
        BranchDefinition(NOT_FOUND, "Creatio returned no accessible account for this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned malformed or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Creatio returned an account page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the account list.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned invalid or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Creatio created the account.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Creatio updated the account.", False),
        BranchDefinition(NOT_FOUND, "No accessible account has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the update.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Creatio deleted the account.", False),
        BranchDefinition(NOT_FOUND, "No accessible account has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_OPPORTUNITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Creatio returned the selected opportunity.", False),
        BranchDefinition(NOT_FOUND, "Creatio returned no accessible opportunity for this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned malformed or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_OPPORTUNITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OPPORTUNITIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Creatio returned an opportunity page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the opportunity list.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned invalid or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Creatio created the opportunity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Creatio updated the opportunity.", False),
        BranchDefinition(NOT_FOUND, "No accessible opportunity has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the update.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Creatio deleted the opportunity.", False),
        BranchDefinition(NOT_FOUND, "No accessible opportunity has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_ACTIVITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Creatio returned the selected activity.", False),
        BranchDefinition(NOT_FOUND, "Creatio returned no accessible activity for this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned malformed or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Creatio returned an activity page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the activity list.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned invalid or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ACTIVITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Creatio created the activity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ACTIVITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Creatio updated the activity.", False),
        BranchDefinition(NOT_FOUND, "No accessible activity has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the update.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ACTIVITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Creatio deleted the activity.", False),
        BranchDefinition(NOT_FOUND, "No accessible activity has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Creatio returned the selected contact.", False),
        BranchDefinition(NOT_FOUND, "Creatio returned no accessible contact for this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned malformed or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Creatio returned a contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the contact list.", True),
        BranchDefinition(INVALID_RESPONSE, "Creatio returned invalid or oversized OData JSON.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Creatio created the contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Creatio updated the contact.", False),
        BranchDefinition(NOT_FOUND, "No accessible contact has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the update.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Creatio deleted the contact.", False),
        BranchDefinition(NOT_FOUND, "No accessible contact has this UUID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Creatio rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
