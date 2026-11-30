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

CONNECTOR_ID = "plaid"
PROVIDER = "plaid"
GET_ACCOUNTS_OPERATION_ID = "getAccounts"
GET_ITEM_OPERATION_ID = "getItem"
REMOVE_ITEM_OPERATION_ID = "removeItem"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"

GET_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Plaid returned the Item's accounts.", False),
        BranchDefinition(NOT_FOUND, "Plaid did not expose the Item.", True),
        BranchDefinition(PROVIDER_REJECTED, "Plaid conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Plaid returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ITEM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ITEM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Plaid returned the linked Item.", False),
        BranchDefinition(NOT_FOUND, "Plaid did not expose the Item.", True),
        BranchDefinition(PROVIDER_REJECTED, "Plaid conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Plaid returned malformed or oversized Item JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are unavailable or invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

REMOVE_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_ITEM_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Plaid removed the Item or confirmed it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Plaid conclusively rejected the removal.", True),
        BranchDefinition(DEFECT, "Connection credentials are unavailable or invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
