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

CONNECTOR_ID = "zendesk-sell"
PROVIDER = "zendesk-sell"
LIST_RECORDS_OPERATION_ID = "listRecords"
GET_RECORD_OPERATION_ID = "getRecord"
CREATE_RECORD_OPERATION_ID = "createRecord"
UPDATE_RECORD_OPERATION_ID = "updateRecord"
DELETE_RECORD_OPERATION_ID = "deleteRecord"
CREATE_LEAD_OPERATION_ID = "createLead"
UPDATE_LEAD_OPERATION_ID = "updateLead"
DELETE_LEAD_OPERATION_ID = "deleteLead"
LIST_LEADS_OPERATION_ID = "listLeads"
GET_LEAD_OPERATION_ID = "getLead"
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

LIST_RECORDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RECORDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Zendesk Sell returned a record page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk Sell returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Resource or page input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_RECORD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RECORD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Zendesk Sell returned the record.", False),
        BranchDefinition(NOT_FOUND, "The record does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk Sell returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Resource or ID input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_RECORD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Zendesk Sell created the record.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the create.", True),
        BranchDefinition(DEFECT, "Resource, fields, or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The create may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_RECORD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Zendesk Sell updated the record.", False),
        BranchDefinition(NOT_FOUND, "The record does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk Sell returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Resource, fields, ID, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_RECORD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Zendesk Sell deleted the record.", False),
        BranchDefinition(NOT_FOUND, "The record does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the delete.", True),
        BranchDefinition(DEFECT, "Resource, ID, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_LEAD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_LEAD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Zendesk Sell created the lead.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the lead.", True),
        BranchDefinition(DEFECT, "Lead input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The create may have succeeded but could not be confirmed.", True),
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
        BranchDefinition(UPDATED, "Zendesk Sell updated the lead.", False),
        BranchDefinition(NOT_FOUND, "The lead does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk Sell returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Lead input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Zendesk Sell deleted the lead.", False),
        BranchDefinition(NOT_FOUND, "The lead does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell rejected the delete.", True),
        BranchDefinition(DEFECT, "Lead ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_LEADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LEADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Zendesk Sell returned the selected lead page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk Sell returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid page input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_LEAD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LEAD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Zendesk Sell returned the selected lead.", False),
        BranchDefinition(NOT_FOUND, "No lead matches this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk Sell conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk Sell returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid lead ID or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
