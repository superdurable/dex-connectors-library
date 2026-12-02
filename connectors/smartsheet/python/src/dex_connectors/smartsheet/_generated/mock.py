# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ColumnPage, ColumnSummary, FolderSummary, GetColumnInput, GetFolderInput, GetRowInput, GetSheetInput, GetWorkspaceInput, ListColumnsInput, ListSheetsInput, ListWorkspacesInput, Sheet, SheetColumn, SheetPage, SheetRow, SheetSummary, WorkspacePage, WorkspaceSummary
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_COLUMN_DEFINITION, GET_FOLDER_DEFINITION, GET_ROW_DEFINITION, GET_SHEET_DEFINITION, GET_WORKSPACE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COLUMNS_DEFINITION, LIST_SHEETS_DEFINITION, LIST_WORKSPACES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_sheets_listed(value: SheetPage, failure: Failure | None = None) -> Case[SheetPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sheets_listed, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_sheets_provider_rejected(value: SheetPage, failure: Failure | None = None) -> Case[SheetPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sheets_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_sheets_invalid_response(value: SheetPage, failure: Failure | None = None) -> Case[SheetPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sheets_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_sheets_defect(value: SheetPage, failure: Failure | None = None) -> Case[SheetPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sheets_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_sheets_retry(failure: Failure, after_seconds: float = 0) -> Case[SheetPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sheets_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_sheets_default_answer() -> Case[SheetPage]:
    return Case.branch_result(LISTED, SheetPage(sheets=(SheetSummary(id=1001, name='Meridian Planning'),), page_number=1, total_count=1))

setattr(list_sheets_default_answer, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_sheets_invalid_key() -> Case[SheetPage]:
    return Case.branch_result(PROVIDER_REJECTED, SheetPage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listSheets", "Smartsheet rejected the token."))

setattr(list_sheets_invalid_key, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_found(value: Sheet, failure: Failure | None = None) -> Case[Sheet]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_sheet_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_not_found(value: Sheet, failure: Failure | None = None) -> Case[Sheet]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_sheet_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_provider_rejected(value: Sheet, failure: Failure | None = None) -> Case[Sheet]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_sheet_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_invalid_response(value: Sheet, failure: Failure | None = None) -> Case[Sheet]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_sheet_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_defect(value: Sheet, failure: Failure | None = None) -> Case[Sheet]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_sheet_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_retry(failure: Failure, after_seconds: float = 0) -> Case[Sheet]:
    return Case.retry(failure, after_seconds)

setattr(get_sheet_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_default_answer() -> Case[Sheet]:
    return Case.branch_result(FOUND, Sheet(id=1001, name='Meridian Planning', columns=(SheetColumn(id=2001, title='Task'),), rows=()))

setattr(get_sheet_default_answer, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_sheet_invalid_key() -> Case[Sheet]:
    return Case.branch_result(PROVIDER_REJECTED, Sheet(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "getSheet", "Smartsheet rejected the token."))

setattr(get_sheet_invalid_key, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_row_found(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_row_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_row_not_found(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_row_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_row_provider_rejected(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_row_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_row_invalid_response(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_row_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_row_defect(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_row_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_row_retry(failure: Failure, after_seconds: float = 0) -> Case[SheetRow]:
    return Case.retry(failure, after_seconds)

setattr(get_row_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_row_found_default() -> Case[SheetRow]:
    return Case.branch_result(FOUND, SheetRow(id=3001, cells=('{"columnId":2001,"value":"Planning"}',)))

setattr(get_row_found_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_columns_listed(value: ColumnPage, failure: Failure | None = None) -> Case[ColumnPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_columns_listed, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_columns_provider_rejected(value: ColumnPage, failure: Failure | None = None) -> Case[ColumnPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_columns_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_columns_invalid_response(value: ColumnPage, failure: Failure | None = None) -> Case[ColumnPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_columns_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_columns_defect(value: ColumnPage, failure: Failure | None = None) -> Case[ColumnPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_columns_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_columns_retry(failure: Failure, after_seconds: float = 0) -> Case[ColumnPage]:
    return Case.retry(failure, after_seconds)

setattr(list_columns_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_columns_listed_default() -> Case[ColumnPage]:
    return Case.branch_result(LISTED, ColumnPage(columns=(ColumnSummary(id=2001, title='Task', type='TEXT_NUMBER'),), page_number=1, total_count=1))

setattr(list_columns_listed_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_column_found(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_column_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_column_not_found(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_column_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_column_provider_rejected(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_column_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_column_invalid_response(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_column_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_column_defect(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_column_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_column_retry(failure: Failure, after_seconds: float = 0) -> Case[ColumnSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_column_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_column_found_default() -> Case[ColumnSummary]:
    return Case.branch_result(FOUND, ColumnSummary(id=2001, title='Task', type='TEXT_NUMBER'))

setattr(get_column_found_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_folder_found(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_folder_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_folder_not_found(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_folder_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_folder_provider_rejected(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_folder_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_folder_invalid_response(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_folder_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_folder_defect(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_folder_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[FolderSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_folder_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_folder_found_default() -> Case[FolderSummary]:
    return Case.branch_result(FOUND, FolderSummary(id=5001, name='Meridian Folder'))

setattr(get_folder_found_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_workspaces_listed(value: WorkspacePage, failure: Failure | None = None) -> Case[WorkspacePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_workspaces_listed, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_workspaces_provider_rejected(value: WorkspacePage, failure: Failure | None = None) -> Case[WorkspacePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_workspaces_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_workspaces_invalid_response(value: WorkspacePage, failure: Failure | None = None) -> Case[WorkspacePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_workspaces_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_workspaces_defect(value: WorkspacePage, failure: Failure | None = None) -> Case[WorkspacePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_workspaces_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_workspaces_retry(failure: Failure, after_seconds: float = 0) -> Case[WorkspacePage]:
    return Case.retry(failure, after_seconds)

setattr(list_workspaces_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def list_workspaces_listed_default() -> Case[WorkspacePage]:
    return Case.branch_result(LISTED, WorkspacePage(workspaces=(WorkspaceSummary(id=4001, name='Meridian Workspace'),), last_key=''))

setattr(list_workspaces_listed_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_workspace_found(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_workspace_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_workspace_not_found(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_workspace_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_workspace_provider_rejected(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_workspace_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_workspace_invalid_response(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_workspace_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_workspace_defect(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_workspace_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_workspace_retry(failure: Failure, after_seconds: float = 0) -> Case[WorkspaceSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_workspace_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def get_workspace_found_default() -> Case[WorkspaceSummary]:
    return Case.branch_result(FOUND, WorkspaceSummary(id=4001, name='Meridian Workspace'))

setattr(get_workspace_found_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")


class Mock:

    def __init__(self, connection_name: str = "smartsheet") -> None:
        self.list_sheets_script: Query[ListSheetsInput, SheetPage] = Query(LIST_SHEETS_DEFINITION)
        self.list_sheets_script.default(list_sheets_default_answer())
        self.get_sheet_script: Query[GetSheetInput, Sheet] = Query(GET_SHEET_DEFINITION)
        self.get_sheet_script.default(get_sheet_default_answer())
        self.get_row_script: Query[GetRowInput, SheetRow] = Query(GET_ROW_DEFINITION)
        self.get_row_script.default(get_row_found_default())
        self.list_columns_script: Query[ListColumnsInput, ColumnPage] = Query(LIST_COLUMNS_DEFINITION)
        self.list_columns_script.default(list_columns_listed_default())
        self.get_column_script: Query[GetColumnInput, ColumnSummary] = Query(GET_COLUMN_DEFINITION)
        self.get_column_script.default(get_column_found_default())
        self.get_folder_script: Query[GetFolderInput, FolderSummary] = Query(GET_FOLDER_DEFINITION)
        self.get_folder_script.default(get_folder_found_default())
        self.list_workspaces_script: Query[ListWorkspacesInput, WorkspacePage] = Query(LIST_WORKSPACES_DEFINITION)
        self.list_workspaces_script.default(list_workspaces_listed_default())
        self.get_workspace_script: Query[GetWorkspaceInput, WorkspaceSummary] = Query(GET_WORKSPACE_DEFINITION)
        self.get_workspace_script.default(get_workspace_found_default())
        self._connection = new_connection_with_operations(
            list_sheets=self.list_sheets_script,
            get_sheet=self.get_sheet_script,
            get_row=self.get_row_script,
            list_columns=self.list_columns_script,
            get_column=self.get_column_script,
            get_folder=self.get_folder_script,
            list_workspaces=self.list_workspaces_script,
            get_workspace=self.get_workspace_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.smartsheet.smartsheetmock")

__all__ = [
    "Mock",
    "list_sheets_listed",
    "list_sheets_provider_rejected",
    "list_sheets_invalid_response",
    "list_sheets_defect",
    "list_sheets_retry",
    "list_sheets_default_answer",
    "list_sheets_invalid_key",
    "get_sheet_found",
    "get_sheet_not_found",
    "get_sheet_provider_rejected",
    "get_sheet_invalid_response",
    "get_sheet_defect",
    "get_sheet_retry",
    "get_sheet_default_answer",
    "get_sheet_invalid_key",
    "get_row_found",
    "get_row_not_found",
    "get_row_provider_rejected",
    "get_row_invalid_response",
    "get_row_defect",
    "get_row_retry",
    "get_row_found_default",
    "list_columns_listed",
    "list_columns_provider_rejected",
    "list_columns_invalid_response",
    "list_columns_defect",
    "list_columns_retry",
    "list_columns_listed_default",
    "get_column_found",
    "get_column_not_found",
    "get_column_provider_rejected",
    "get_column_invalid_response",
    "get_column_defect",
    "get_column_retry",
    "get_column_found_default",
    "get_folder_found",
    "get_folder_not_found",
    "get_folder_provider_rejected",
    "get_folder_invalid_response",
    "get_folder_defect",
    "get_folder_retry",
    "get_folder_found_default",
    "list_workspaces_listed",
    "list_workspaces_provider_rejected",
    "list_workspaces_invalid_response",
    "list_workspaces_defect",
    "list_workspaces_retry",
    "list_workspaces_listed_default",
    "get_workspace_found",
    "get_workspace_not_found",
    "get_workspace_provider_rejected",
    "get_workspace_invalid_response",
    "get_workspace_defect",
    "get_workspace_retry",
    "get_workspace_found_default",
]
