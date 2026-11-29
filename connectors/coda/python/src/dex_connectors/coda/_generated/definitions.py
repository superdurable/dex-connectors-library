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

CONNECTOR_ID = "coda"
PROVIDER = "coda"
LIST_ROWS_OPERATION_ID = "listRows"
GET_ROW_OPERATION_ID = "getRow"
LIST_DOCS_OPERATION_ID = "listDocs"
GET_DOC_OPERATION_ID = "getDoc"
LIST_TABLES_OPERATION_ID = "listTables"
GET_TABLE_OPERATION_ID = "getTable"
LIST_COLUMNS_OPERATION_ID = "listColumns"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_ROWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ROWS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of rows in a Coda table.", False),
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
        BranchDefinition(FOUND, "Get one row in a Coda table.", False),
        BranchDefinition(NOT_FOUND, "The requested provider resource does not exist or is not visible.", True),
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

LIST_DOCS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DOCS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Coda returned the doc page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Coda conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Coda returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DOC_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DOC_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Coda returned the doc.", False),
        BranchDefinition(NOT_FOUND, "The doc does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Coda conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Coda returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TABLES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TABLES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Coda returned the table page.", False),
        BranchDefinition(NOT_FOUND, "The doc does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Coda conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Coda returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TABLE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TABLE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Coda returned the table.", False),
        BranchDefinition(NOT_FOUND, "The table does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Coda conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Coda returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_COLUMNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COLUMNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Coda returned the column page.", False),
        BranchDefinition(NOT_FOUND, "The table does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Coda conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Coda returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
