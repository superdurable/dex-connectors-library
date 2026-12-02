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

CONNECTOR_ID = "smartsheet"
PROVIDER = "smartsheet"
LIST_SHEETS_OPERATION_ID = "listSheets"
GET_SHEET_OPERATION_ID = "getSheet"
GET_ROW_OPERATION_ID = "getRow"
LIST_COLUMNS_OPERATION_ID = "listColumns"
GET_COLUMN_OPERATION_ID = "getColumn"
GET_FOLDER_OPERATION_ID = "getFolder"
LIST_WORKSPACES_OPERATION_ID = "listWorkspaces"
GET_WORKSPACE_OPERATION_ID = "getWorkspace"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_SHEETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SHEETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Smartsheet returned the requested data.", False),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SHEET_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SHEET_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Smartsheet returned the requested data.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet does not have the requested resource.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ROW_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ROW_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Smartsheet returned the row.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet did not find the row.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned malformed row JSON.", True),
        BranchDefinition(DEFECT, "Row ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_COLUMNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COLUMNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Smartsheet returned the column page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned invalid column JSON.", True),
        BranchDefinition(DEFECT, "Sheet ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_COLUMN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COLUMN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Smartsheet returned the column.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet did not find the column.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned invalid column JSON.", True),
        BranchDefinition(DEFECT, "Sheet or column ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_FOLDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FOLDER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Smartsheet found the folder.", False),
        BranchDefinition(NOT_FOUND, "Folder notFound outcome.", True),
        BranchDefinition(PROVIDER_REJECTED, "Folder providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Folder invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Folder defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_WORKSPACES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_WORKSPACES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Smartsheet listed the workspace.", False),
        BranchDefinition(PROVIDER_REJECTED, "Workspace providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Workspace invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Workspace defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_WORKSPACE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_WORKSPACE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Smartsheet found the workspace.", False),
        BranchDefinition(NOT_FOUND, "Workspace notFound outcome.", True),
        BranchDefinition(PROVIDER_REJECTED, "Workspace providerRejected outcome.", True),
        BranchDefinition(INVALID_RESPONSE, "Workspace invalidResponse outcome.", True),
        BranchDefinition(DEFECT, "Workspace defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
