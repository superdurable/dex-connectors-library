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

CONNECTOR_ID = "amazon-dynamodb"
PROVIDER = "amazon-dynamodb"
GET_ITEM_OPERATION_ID = "getItem"
PUT_ITEM_OPERATION_ID = "putItem"
UPDATE_ITEM_OPERATION_ID = "updateItem"
DELETE_ITEM_OPERATION_ID = "deleteItem"
SCAN_ITEMS_OPERATION_ID = "scanItems"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
MISSING = "missing"
PROVIDER_REJECTED = "providerRejected"
SCANNED = "scanned"
UPDATED = "updated"
WRITTEN = "written"

GET_ITEM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ITEM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "DynamoDB returned the item.", False),
        BranchDefinition(MISSING, "The table has no item with that key.", True),
        BranchDefinition(PROVIDER_REJECTED, "DynamoDB conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "DynamoDB returned malformed or oversized item JSON.", True),
        BranchDefinition(DEFECT, "The table, key, endpoint, Region, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

PUT_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUT_ITEM_OPERATION_ID),
    (
        BranchDefinition(WRITTEN, "DynamoDB accepted the item replacement.", False),
        BranchDefinition(PROVIDER_REJECTED, "DynamoDB conclusively rejected the write or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "DynamoDB returned malformed or oversized write JSON.", True),
        BranchDefinition(DEFECT, "The table or item is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ITEM_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "DynamoDB accepted the absolute attribute update.", False),
        BranchDefinition(PROVIDER_REJECTED, "DynamoDB conclusively rejected the update or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "DynamoDB returned malformed or oversized update JSON.", True),
        BranchDefinition(DEFECT, "The table, key, or attributes are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ITEM_OPERATION_ID),
    (
        BranchDefinition(DELETED, "DynamoDB accepted the deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "DynamoDB conclusively rejected the deletion or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "DynamoDB returned malformed or oversized deletion JSON.", True),
        BranchDefinition(DEFECT, "The table or key is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SCAN_ITEMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SCAN_ITEMS_OPERATION_ID),
    (
        BranchDefinition(SCANNED, "DynamoDB returned an item page, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "DynamoDB conclusively rejected the scan or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "DynamoDB returned malformed or oversized page JSON.", True),
        BranchDefinition(DEFECT, "The table, limit, or continuation key is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
