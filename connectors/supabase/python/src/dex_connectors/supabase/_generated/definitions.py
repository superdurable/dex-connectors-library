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

CONNECTOR_ID = "supabase"
PROVIDER = "supabase"
UPSERT_ROWS_OPERATION_ID = "upsertRows"
SELECT_ROWS_OPERATION_ID = "selectRows"
GET_ROW_OPERATION_ID = "getRow"
UPDATE_ROW_OPERATION_ID = "updateRow"
DELETE_ROW_OPERATION_ID = "deleteRow"
CREATE_ROW_OPERATION_ID = "createRow"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SELECTED = "selected"
UNCERTAIN = "uncertain"
UPDATED = "updated"
UPSERTED = "upserted"

UPSERT_ROWS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_ROWS_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "Upsert rows with a declared unique conflict key and merge duplicates.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected; a malformed or oversized upsert response is an unknown outcome that retries the safe upsert.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SELECT_ROWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SELECT_ROWS_OPERATION_ID),
    (
        BranchDefinition(SELECTED, "Select a bounded page of table rows through PostgREST.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ROW_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ROW_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The matching row was returned.", False),
        BranchDefinition(NOT_FOUND, "No row matched the equality filter.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ROW_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Matching rows were updated.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ROW_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Matching rows were deleted, or were already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ROW_OPERATION_ID),
    (
        BranchDefinition(CREATED, "The row was inserted or confirmed by its unique key.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the insert.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The insert may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
