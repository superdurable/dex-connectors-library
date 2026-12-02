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
    TriggerDefinition,
    TriggerRef,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "google-sheets"
PROVIDER = "google"
GET_VALUES_OPERATION_ID = "getValues"
FIND_ROW_OPERATION_ID = "findRow"
UPSERT_ROW_OPERATION_ID = "upsertRow"
GET_SPREADSHEET_OPERATION_ID = "getSpreadsheet"
CREATE_SPREADSHEET_OPERATION_ID = "createSpreadsheet"
DELETE_SPREADSHEET_OPERATION_ID = "deleteSpreadsheet"
CREATE_SHEET_OPERATION_ID = "createSheet"
DELETE_SHEET_OPERATION_ID = "deleteSheet"
CLEAR_VALUES_OPERATION_ID = "clearValues"
APPEND_ROW_OPERATION_ID = "appendRow"
UPDATE_ROW_OPERATION_ID = "updateRow"
APPENDED = "appended"
CLEARED = "cleared"
CONFLICT = "conflict"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
READ = "read"
UNCERTAIN = "uncertain"
UPDATED = "updated"
UPSERTED = "upserted"

GET_VALUES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_VALUES_OPERATION_ID),
    (
        BranchDefinition(READ, "The range was read.", False),
        BranchDefinition(NOT_FOUND, "The spreadsheet or range does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the range read.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned an invalid or oversized range response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

FIND_ROW_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, FIND_ROW_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Exactly one matching row was found.", False),
        BranchDefinition(NOT_FOUND, "No matching row exists.", True),
        BranchDefinition(CONFLICT, "More than one matching row exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the row query.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned an invalid or oversized row response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPSERT_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_ROW_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "One row was inserted or updated.", False),
        BranchDefinition(CONFLICT, "Existing duplicate key rows prevent a safe write before any append of this Step.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the row write.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned an invalid or oversized pre-write response.", True),
        BranchDefinition(UNCERTAIN, "A possible append was not confirmed by its key: at the send cap, after Google accepted it, or beside duplicate key rows.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=30), 5, timedelta(seconds=120)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_SPREADSHEET_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SPREADSHEET_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned spreadsheet metadata.", False),
        BranchDefinition(NOT_FOUND, "The spreadsheet is unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed metadata.", True),
        BranchDefinition(DEFECT, "Local spreadsheet ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SPREADSHEET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SPREADSHEET_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Google created the spreadsheet.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without a returned spreadsheet ID.", True),
        BranchDefinition(DEFECT, "Local title or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_SPREADSHEET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SPREADSHEET_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Google deleted the spreadsheet or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the delete.", True),
        BranchDefinition(DEFECT, "Local spreadsheet ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_SHEET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SHEET_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Google added the tab.", False),
        BranchDefinition(NOT_FOUND, "The spreadsheet does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google rejected the new tab.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed tab metadata.", True),
        BranchDefinition(DEFECT, "Local spreadsheet ID or title is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SHEET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SHEET_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Google deleted the tab or it was already absent.", False),
        BranchDefinition(NOT_FOUND, "The spreadsheet does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google rejected the tab deletion.", True),
        BranchDefinition(DEFECT, "Local spreadsheet or tab ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CLEAR_VALUES_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CLEAR_VALUES_OPERATION_ID),
    (
        BranchDefinition(CLEARED, "Google cleared the range.", False),
        BranchDefinition(NOT_FOUND, "The spreadsheet or range does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google rejected the clear.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed clear metadata.", True),
        BranchDefinition(DEFECT, "Local spreadsheet ID or range is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

APPEND_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, APPEND_ROW_OPERATION_ID),
    (
        BranchDefinition(APPENDED, "Google appended the row.", False),
        BranchDefinition(NOT_FOUND, "The spreadsheet or sheet does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google rejected the append.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired. Malformed append metadata leaves the write unconfirmed.", True),
        BranchDefinition(UNCERTAIN, "The bounded send cap ended without confirmation.", True),
        BranchDefinition(DEFECT, "Local spreadsheet ID, tab, or values are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ROW_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Google replaced the row.", False),
        BranchDefinition(NOT_FOUND, "The spreadsheet or sheet does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google rejected the replacement.", True),
        BranchDefinition(DEFECT, "Local spreadsheet ID, tab, row, or values are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ROW_ADDED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="rowAdded"),
    description="Receive each row appended below the last processed row of one picked spreadsheet tab.",
)
