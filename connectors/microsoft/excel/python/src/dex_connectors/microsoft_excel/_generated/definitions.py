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

CONNECTOR_ID = "microsoft-excel"
PROVIDER = "microsoft"
GET_TABLE_ROWS_OPERATION_ID = "getTableRows"
GET_VALUES_OPERATION_ID = "getValues"
UPDATE_VALUES_OPERATION_ID = "updateValues"
APPEND_TABLE_ROWS_OPERATION_ID = "appendTableRows"
LIST_TABLE_COLUMNS_OPERATION_ID = "listTableColumns"
FIND_TABLE_ROW_OPERATION_ID = "findTableRow"
LIST_WORKSHEETS_OPERATION_ID = "listWorksheets"
LIST_WORKBOOKS_OPERATION_ID = "listWorkbooks"
CREATE_WORKSHEET_OPERATION_ID = "createWorksheet"
APPENDED = "appended"
COLUMNS_MISMATCH = "columnsMismatch"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NAME_CONFLICT = "nameConflict"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
READ = "read"
TOO_LARGE = "tooLarge"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_TABLE_ROWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TABLE_ROWS_OPERATION_ID),
    (
        BranchDefinition(READ, "The table's columns and data rows were read within the configured limits.", False),
        BranchDefinition(NOT_FOUND, "The workbook, or the table in it, does not exist or the connection cannot see it.", True),
        BranchDefinition(TOO_LARGE, "The table holds more cells than the configured limit or its response exceeds the response limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft conclusively rejected the read, such as a revoked grant, a missing permission, or a workbook Excel cannot open.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft returned an invalid table response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_VALUES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_VALUES_OPERATION_ID),
    (
        BranchDefinition(READ, "The range was read.", False),
        BranchDefinition(NOT_FOUND, "The workbook, or the worksheet in it, does not exist or the connection cannot see it.", True),
        BranchDefinition(TOO_LARGE, "The range response exceeds the configured response limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft conclusively rejected the read, such as a revoked grant, a missing permission, or an address Excel rejects.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft returned an invalid range response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_VALUES_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_VALUES_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The range holds the requested values, written by this attempt or an earlier attempt of the same Step execution.", False),
        BranchDefinition(NOT_FOUND, "The workbook, or the worksheet in it, does not exist or the connection cannot see it.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft conclusively rejected the write, such as a protected worksheet, merged cells, or a missing permission.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

APPEND_TABLE_ROWS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, APPEND_TABLE_ROWS_OPERATION_ID),
    (
        BranchDefinition(APPENDED, "The table holds every requested key: this attempt appended the missing rows, or an earlier attempt or Flow already had.", False),
        BranchDefinition(NOT_FOUND, "The workbook, or the table in it, does not exist or the connection cannot see it; nothing was written.", True),
        BranchDefinition(COLUMNS_MISMATCH, "The table has no column with the key column's name or with a name a row uses; nothing was written.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft conclusively rejected the append or the key lookup, such as a protected worksheet or a missing permission; nothing was written.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft returned an invalid or oversized response before the append was sent.", True),
        BranchDefinition(UNCERTAIN, "The append reached the send cap, or a send was refused after an earlier unconfirmed send, and the table still does not show every row.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=60), 5, timedelta(seconds=300)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_TABLE_COLUMNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TABLE_COLUMNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The table columns were listed.", False),
        BranchDefinition(NOT_FOUND, "The workbook or table was not found.", True),
        BranchDefinition(TOO_LARGE, "The response exceeds the configured limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the column read.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned invalid table columns.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

FIND_TABLE_ROW_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, FIND_TABLE_ROW_OPERATION_ID),
    (
        BranchDefinition(FOUND, "A matching row was found.", False),
        BranchDefinition(NOT_FOUND, "The workbook, table, or row was not found.", True),
        BranchDefinition(TOO_LARGE, "The table exceeds the configured limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the table read.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned an invalid table response.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_WORKSHEETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_WORKSHEETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The workbook worksheets were listed.", False),
        BranchDefinition(NOT_FOUND, "The workbook was not found.", True),
        BranchDefinition(TOO_LARGE, "The response exceeds the configured limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the worksheet read.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned an invalid worksheet list.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_WORKBOOKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_WORKBOOKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One page of workbooks was listed.", False),
        BranchDefinition(NOT_FOUND, "The drive was not found.", True),
        BranchDefinition(TOO_LARGE, "The response exceeds the configured limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the drive search.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned an invalid workbook page.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_WORKSHEET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_WORKSHEET_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Excel confirmed the newly created worksheet.", False),
        BranchDefinition(NAME_CONFLICT, "A worksheet already held that name before the first send.", True),
        BranchDefinition(PROVIDER_REJECTED, "Graph rejected the worksheet creation.", True),
        BranchDefinition(INVALID_RESPONSE, "Graph returned an invalid worksheet.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached and the worksheet creation cannot be uniquely confirmed.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
