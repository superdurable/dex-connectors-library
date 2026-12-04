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

CONNECTOR_ID = "pinterest"
PROVIDER = "pinterest"
GET_BOARD_OPERATION_ID = "getBoard"
GET_PIN_OPERATION_ID = "getPin"
LIST_BOARDS_OPERATION_ID = "listBoards"
LIST_BOARD_PINS_OPERATION_ID = "listBoardPins"
LIST_BOARD_SECTIONS_OPERATION_ID = "listBoardSections"
LIST_BOARD_SECTION_PINS_OPERATION_ID = "listBoardSectionPins"
LIST_PINS_OPERATION_ID = "listPins"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

GET_BOARD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BOARD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Pinterest returned the board.", False),
        BranchDefinition(NOT_FOUND, "Pinterest did not find the board.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pinterest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinterest returned malformed or oversized board JSON.", True),
        BranchDefinition(DEFECT, "Local board ID or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PIN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PIN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Pinterest returned the Pin.", False),
        BranchDefinition(NOT_FOUND, "Pinterest did not find the Pin.", True),
        BranchDefinition(PROVIDER_REJECTED, "Pinterest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinterest returned malformed or oversized Pin JSON.", True),
        BranchDefinition(DEFECT, "Local Pin ID or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BOARDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOARDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Pinterest returned the selected board page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinterest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinterest returned malformed or oversized board JSON.", True),
        BranchDefinition(DEFECT, "Local page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BOARD_PINS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOARD_PINS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Pinterest returned the selected board Pin page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinterest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinterest returned malformed or oversized Pin JSON.", True),
        BranchDefinition(DEFECT, "Local board ID or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BOARD_SECTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOARD_SECTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Pinterest returned the selected board section page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinterest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinterest returned malformed or oversized section JSON.", True),
        BranchDefinition(DEFECT, "Local board ID or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_BOARD_SECTION_PINS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BOARD_SECTION_PINS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Pinterest returned the selected section Pin page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinterest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinterest returned malformed or oversized Pin JSON.", True),
        BranchDefinition(DEFECT, "Local board or section ID or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PINS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PINS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Pinterest returned the selected Pin page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Pinterest conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Pinterest returned malformed or oversized Pin JSON.", True),
        BranchDefinition(DEFECT, "Local page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
