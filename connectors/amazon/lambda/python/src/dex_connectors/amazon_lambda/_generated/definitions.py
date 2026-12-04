# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "amazon-lambda"
PROVIDER = "amazon-lambda"
GET_FUNCTION_OPERATION_ID = "getFunction"
LIST_FUNCTIONS_OPERATION_ID = "listFunctions"
UPDATE_FUNCTION_DESCRIPTION_OPERATION_ID = "updateFunctionDescription"
DELETE_FUNCTION_OPERATION_ID = "deleteFunction"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MISSING = "missing"
PROVIDER_REJECTED = "providerRejected"
UPDATED = "updated"

GET_FUNCTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FUNCTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "AWS returned the function configuration.", False),
        BranchDefinition(MISSING, "The function does not exist in the selected Region.", True),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "AWS returned malformed or oversized function metadata.", True),
        BranchDefinition(DEFECT, "The function name, endpoint, Region, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_FUNCTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FUNCTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "AWS returned a page of functions.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "AWS returned malformed or oversized function metadata.", True),
        BranchDefinition(DEFECT, "The page input or connection settings are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_FUNCTION_DESCRIPTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_FUNCTION_DESCRIPTION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "AWS accepted the description update.", False),
        BranchDefinition(MISSING, "The function does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "AWS returned malformed or oversized metadata.", True),
        BranchDefinition(DEFECT, "The update input or connection settings are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_FUNCTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FUNCTION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The function is absent after deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "AWS conclusively rejected the deletion.", True),
        BranchDefinition(DEFECT, "The function name or connection settings are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
