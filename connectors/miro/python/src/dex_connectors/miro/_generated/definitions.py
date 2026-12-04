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

CONNECTOR_ID = "miro"
PROVIDER = "miro"
LIST_BOARDS_OPERATION_ID = "listBoards"
LIST_BOARD_ITEMS_OPERATION_ID = "listBoardItems"
GET_BOARD_ITEM_OPERATION_ID = "getBoardItem"
LIST_BOARD_MEMBERS_OPERATION_ID = "listBoardMembers"
GET_BOARD_OPERATION_ID = "getBoard"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_BOARDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOARDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Miro returned a page of boards.", False),
        BranchDefinition(PROVIDER_REJECTED, "Miro conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Miro returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BOARD_ITEMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOARD_ITEMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Miro returned a page of board items.", False),
        BranchDefinition(NOT_FOUND, "The board was absent or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Miro conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Miro returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_BOARD_ITEM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BOARD_ITEM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Miro returned the board item.", False),
        BranchDefinition(NOT_FOUND, "The item was absent or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Miro conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Miro returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BOARD_MEMBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOARD_MEMBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Miro returned a page of board members.", False),
        BranchDefinition(NOT_FOUND, "The board was absent or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Miro conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Miro returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_BOARD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BOARD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Miro returned the board.", False),
        BranchDefinition(NOT_FOUND, "Miro did not expose the board.", True),
        BranchDefinition(PROVIDER_REJECTED, "Miro conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Miro returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
