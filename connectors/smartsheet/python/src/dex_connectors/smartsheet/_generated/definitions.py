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

CONNECTOR_ID = "smartsheet"
PROVIDER = "smartsheet"
LIST_SHEETS_OPERATION_ID = "listSheets"
GET_SHEET_OPERATION_ID = "getSheet"
GET_ROW_OPERATION_ID = "getRow"
ADD_ROW_OPERATION_ID = "addRow"
UPDATE_ROW_OPERATION_ID = "updateRow"
DELETE_ROW_OPERATION_ID = "deleteRow"
CREATE_SHEET_IN_WORKSPACE_OPERATION_ID = "createSheetInWorkspace"
CREATE_SHEET_IN_FOLDER_OPERATION_ID = "createSheetInFolder"
UPDATE_SHEET_OPERATION_ID = "updateSheet"
DELETE_SHEET_OPERATION_ID = "deleteSheet"
LIST_COLUMNS_OPERATION_ID = "listColumns"
GET_COLUMN_OPERATION_ID = "getColumn"
ADD_COLUMN_OPERATION_ID = "addColumn"
UPDATE_COLUMN_OPERATION_ID = "updateColumn"
DELETE_COLUMN_OPERATION_ID = "deleteColumn"
GET_FOLDER_OPERATION_ID = "getFolder"
CREATE_FOLDER_IN_WORKSPACE_OPERATION_ID = "createFolderInWorkspace"
CREATE_FOLDER_IN_FOLDER_OPERATION_ID = "createFolderInFolder"
UPDATE_FOLDER_OPERATION_ID = "updateFolder"
DELETE_FOLDER_OPERATION_ID = "deleteFolder"
LIST_WORKSPACES_OPERATION_ID = "listWorkspaces"
GET_WORKSPACE_OPERATION_ID = "getWorkspace"
CREATE_WORKSPACE_OPERATION_ID = "createWorkspace"
UPDATE_WORKSPACE_OPERATION_ID = "updateWorkspace"
DELETE_WORKSPACE_OPERATION_ID = "deleteWorkspace"
ADDED = "added"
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

ADD_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_ROW_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Smartsheet added the row.", False),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the row.", True),
        BranchDefinition(UNCERTAIN, "The row create outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Row input or credentials are invalid.", True),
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
        BranchDefinition(UPDATED, "Smartsheet updated the row.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet did not find the row.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned malformed row JSON.", True),
        BranchDefinition(DEFECT, "Row input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ROW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ROW_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Smartsheet deleted the row.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet did not find the row.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the delete.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned malformed delete confirmation.", True),
        BranchDefinition(DEFECT, "Row ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_SHEET_IN_WORKSPACE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SHEET_IN_WORKSPACE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Smartsheet created the sheet.", False),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet providerRejected outcome for the sheet.", True),
        BranchDefinition(UNCERTAIN, "The sheet create outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Sheet input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_SHEET_IN_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SHEET_IN_FOLDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Smartsheet created the sheet.", False),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet providerRejected outcome for the sheet.", True),
        BranchDefinition(UNCERTAIN, "The sheet create outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Sheet input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SHEET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SHEET_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Smartsheet updated the sheet.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet notFound outcome for the sheet.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet providerRejected outcome for the sheet.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet invalidResponse outcome for the sheet.", True),
        BranchDefinition(DEFECT, "Sheet input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SHEET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SHEET_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Smartsheet deleted the sheet.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet notFound outcome for the sheet.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet providerRejected outcome for the sheet.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet invalidResponse outcome for the sheet.", True),
        BranchDefinition(DEFECT, "Sheet input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

ADD_COLUMN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_COLUMN_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Smartsheet added the column.", False),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the column.", True),
        BranchDefinition(UNCERTAIN, "Column creation cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Column input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_COLUMN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_COLUMN_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Smartsheet renamed the column.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet did not find the column.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the rename.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned invalid column JSON.", True),
        BranchDefinition(DEFECT, "Column input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_COLUMN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_COLUMN_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Smartsheet deleted the column.", False),
        BranchDefinition(NOT_FOUND, "Smartsheet did not find the column.", True),
        BranchDefinition(PROVIDER_REJECTED, "Smartsheet rejected the delete.", True),
        BranchDefinition(INVALID_RESPONSE, "Smartsheet returned invalid delete confirmation.", True),
        BranchDefinition(DEFECT, "Column ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=45),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_FOLDER_IN_WORKSPACE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FOLDER_IN_WORKSPACE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Smartsheet created the folder.", False),
        BranchDefinition(PROVIDER_REJECTED, "Folder providerRejected outcome.", True),
        BranchDefinition(UNCERTAIN, "Folder uncertain outcome.", True),
        BranchDefinition(DEFECT, "Folder defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_FOLDER_IN_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FOLDER_IN_FOLDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Smartsheet created the folder.", False),
        BranchDefinition(PROVIDER_REJECTED, "Folder providerRejected outcome.", True),
        BranchDefinition(UNCERTAIN, "Folder uncertain outcome.", True),
        BranchDefinition(DEFECT, "Folder defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Smartsheet updated the folder.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Smartsheet deleted the folder.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_WORKSPACE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_WORKSPACE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Smartsheet created the workspace.", False),
        BranchDefinition(PROVIDER_REJECTED, "Workspace providerRejected outcome.", True),
        BranchDefinition(UNCERTAIN, "Workspace uncertain outcome.", True),
        BranchDefinition(DEFECT, "Workspace defect outcome.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_WORKSPACE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_WORKSPACE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Smartsheet updated the workspace.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_WORKSPACE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_WORKSPACE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Smartsheet deleted the workspace.", False),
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
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
