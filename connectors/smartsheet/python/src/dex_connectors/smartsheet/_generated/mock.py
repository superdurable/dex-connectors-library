# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AddColumnInput, AddRowInput, ColumnPage, ColumnSummary, CreateFolderInFolderInput, CreateFolderInWorkspaceInput, CreateSheetInFolderInput, CreateSheetInWorkspaceInput, CreateWorkspaceInput, DeleteColumnInput, DeleteColumnOutput, DeleteFolderInput, DeleteFolderOutput, DeleteRowInput, DeleteRowOutput, DeleteSheetInput, DeleteSheetOutput, DeleteWorkspaceInput, DeleteWorkspaceOutput, FolderSummary, GetColumnInput, GetFolderInput, GetRowInput, GetSheetInput, GetWorkspaceInput, ListColumnsInput, ListSheetsInput, ListWorkspacesInput, RowCellInput, Sheet, SheetColumn, SheetPage, SheetRow, SheetSummary, UpdateColumnInput, UpdateFolderInput, UpdateRowInput, UpdateSheetInput, UpdateWorkspaceInput, WorkspacePage, WorkspaceSummary
from .definitions import CONNECTOR_ID, ADDED, ADD_COLUMN_DEFINITION, ADD_ROW_DEFINITION, CREATED, CREATE_FOLDER_IN_FOLDER_DEFINITION, CREATE_FOLDER_IN_WORKSPACE_DEFINITION, CREATE_SHEET_IN_FOLDER_DEFINITION, CREATE_SHEET_IN_WORKSPACE_DEFINITION, CREATE_WORKSPACE_DEFINITION, DEFECT, DELETED, DELETE_COLUMN_DEFINITION, DELETE_FOLDER_DEFINITION, DELETE_ROW_DEFINITION, DELETE_SHEET_DEFINITION, DELETE_WORKSPACE_DEFINITION, FOUND, GET_COLUMN_DEFINITION, GET_FOLDER_DEFINITION, GET_ROW_DEFINITION, GET_SHEET_DEFINITION, GET_WORKSPACE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COLUMNS_DEFINITION, LIST_SHEETS_DEFINITION, LIST_WORKSPACES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_COLUMN_DEFINITION, UPDATE_FOLDER_DEFINITION, UPDATE_ROW_DEFINITION, UPDATE_SHEET_DEFINITION, UPDATE_WORKSPACE_DEFINITION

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

def add_row_added(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_row_added, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_row_provider_rejected(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_row_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_row_uncertain(value: SheetRow, failure: Failure) -> Case[SheetRow]:
    return Case.uncertain(value, failure)

setattr(add_row_uncertain, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_row_defect(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_row_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_row_retry(failure: Failure, after_seconds: float = 0) -> Case[SheetRow]:
    return Case.retry(failure, after_seconds)

setattr(add_row_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_row_added_default() -> Case[SheetRow]:
    return Case.branch_result(ADDED, SheetRow(id=3001, cells=('{"columnId":2001,"value":"Planning"}',)))

setattr(add_row_added_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_row_updated(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_row_updated, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_row_not_found(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_row_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_row_provider_rejected(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_row_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_row_invalid_response(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_row_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_row_defect(value: SheetRow, failure: Failure | None = None) -> Case[SheetRow]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_row_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_row_retry(failure: Failure, after_seconds: float = 0) -> Case[SheetRow]:
    return Case.retry(failure, after_seconds)

setattr(update_row_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_row_updated_default() -> Case[SheetRow]:
    return Case.branch_result(UPDATED, SheetRow(id=3001, cells=('{"columnId":2001,"value":"Planning"}',)))

setattr(update_row_updated_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_row_deleted(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_row_deleted, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_row_not_found(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_row_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_row_provider_rejected(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_row_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_row_invalid_response(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_row_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_row_defect(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_row_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_row_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_row_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_row_deleted_default() -> Case[DeleteRowOutput]:
    return Case.branch_result(DELETED, DeleteRowOutput(row_id=3001))

setattr(delete_row_deleted_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_workspace_created(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_sheet_in_workspace_created, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_workspace_provider_rejected(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_sheet_in_workspace_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_workspace_uncertain(value: SheetSummary, failure: Failure) -> Case[SheetSummary]:
    return Case.uncertain(value, failure)

setattr(create_sheet_in_workspace_uncertain, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_workspace_defect(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_sheet_in_workspace_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_workspace_retry(failure: Failure, after_seconds: float = 0) -> Case[SheetSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_sheet_in_workspace_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_workspace_created_default() -> Case[SheetSummary]:
    return Case.branch_result(CREATED, SheetSummary(id=1001, name='Meridian Planning'))

setattr(create_sheet_in_workspace_created_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_folder_created(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_sheet_in_folder_created, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_folder_provider_rejected(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_sheet_in_folder_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_folder_uncertain(value: SheetSummary, failure: Failure) -> Case[SheetSummary]:
    return Case.uncertain(value, failure)

setattr(create_sheet_in_folder_uncertain, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_folder_defect(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_sheet_in_folder_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[SheetSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_sheet_in_folder_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_sheet_in_folder_created_default() -> Case[SheetSummary]:
    return Case.branch_result(CREATED, SheetSummary(id=1001, name='Meridian Planning'))

setattr(create_sheet_in_folder_created_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_sheet_updated(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_sheet_updated, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_sheet_not_found(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_sheet_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_sheet_provider_rejected(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_sheet_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_sheet_invalid_response(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_sheet_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_sheet_defect(value: SheetSummary, failure: Failure | None = None) -> Case[SheetSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_sheet_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_sheet_retry(failure: Failure, after_seconds: float = 0) -> Case[SheetSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_sheet_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_sheet_updated_default() -> Case[SheetSummary]:
    return Case.branch_result(UPDATED, SheetSummary(id=1001, name='Meridian Planning'))

setattr(update_sheet_updated_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_sheet_deleted(value: DeleteSheetOutput, failure: Failure | None = None) -> Case[DeleteSheetOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_sheet_deleted, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_sheet_not_found(value: DeleteSheetOutput, failure: Failure | None = None) -> Case[DeleteSheetOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_sheet_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_sheet_provider_rejected(value: DeleteSheetOutput, failure: Failure | None = None) -> Case[DeleteSheetOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_sheet_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_sheet_invalid_response(value: DeleteSheetOutput, failure: Failure | None = None) -> Case[DeleteSheetOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_sheet_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_sheet_defect(value: DeleteSheetOutput, failure: Failure | None = None) -> Case[DeleteSheetOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_sheet_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_sheet_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteSheetOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_sheet_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_sheet_deleted_default() -> Case[DeleteSheetOutput]:
    return Case.branch_result(DELETED, DeleteSheetOutput(sheet_id=1001))

setattr(delete_sheet_deleted_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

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

def add_column_added(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_column_added, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_column_provider_rejected(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_column_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_column_uncertain(value: ColumnSummary, failure: Failure) -> Case[ColumnSummary]:
    return Case.uncertain(value, failure)

setattr(add_column_uncertain, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_column_defect(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_column_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_column_retry(failure: Failure, after_seconds: float = 0) -> Case[ColumnSummary]:
    return Case.retry(failure, after_seconds)

setattr(add_column_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def add_column_added_default() -> Case[ColumnSummary]:
    return Case.branch_result(ADDED, ColumnSummary(id=2001, title='Task', type='TEXT_NUMBER'))

setattr(add_column_added_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_column_updated(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_column_updated, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_column_not_found(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_column_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_column_provider_rejected(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_column_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_column_invalid_response(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_column_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_column_defect(value: ColumnSummary, failure: Failure | None = None) -> Case[ColumnSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_column_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_column_retry(failure: Failure, after_seconds: float = 0) -> Case[ColumnSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_column_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_column_updated_default() -> Case[ColumnSummary]:
    return Case.branch_result(UPDATED, ColumnSummary(id=2001, title='Task', type='TEXT_NUMBER'))

setattr(update_column_updated_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_column_deleted(value: DeleteColumnOutput, failure: Failure | None = None) -> Case[DeleteColumnOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_column_deleted, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_column_not_found(value: DeleteColumnOutput, failure: Failure | None = None) -> Case[DeleteColumnOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_column_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_column_provider_rejected(value: DeleteColumnOutput, failure: Failure | None = None) -> Case[DeleteColumnOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_column_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_column_invalid_response(value: DeleteColumnOutput, failure: Failure | None = None) -> Case[DeleteColumnOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_column_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_column_defect(value: DeleteColumnOutput, failure: Failure | None = None) -> Case[DeleteColumnOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_column_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_column_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteColumnOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_column_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_column_deleted_default() -> Case[DeleteColumnOutput]:
    return Case.branch_result(DELETED, DeleteColumnOutput(column_id=2001))

setattr(delete_column_deleted_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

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

def create_folder_in_workspace_created(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_folder_in_workspace_created, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_workspace_provider_rejected(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_folder_in_workspace_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_workspace_uncertain(value: FolderSummary, failure: Failure) -> Case[FolderSummary]:
    return Case.uncertain(value, failure)

setattr(create_folder_in_workspace_uncertain, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_workspace_defect(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_folder_in_workspace_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_workspace_retry(failure: Failure, after_seconds: float = 0) -> Case[FolderSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_folder_in_workspace_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_workspace_created_default() -> Case[FolderSummary]:
    return Case.branch_result(CREATED, FolderSummary(id=5001, name='Meridian Folder'))

setattr(create_folder_in_workspace_created_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_folder_created(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_folder_in_folder_created, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_folder_provider_rejected(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_folder_in_folder_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_folder_uncertain(value: FolderSummary, failure: Failure) -> Case[FolderSummary]:
    return Case.uncertain(value, failure)

setattr(create_folder_in_folder_uncertain, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_folder_defect(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_folder_in_folder_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[FolderSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_folder_in_folder_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_folder_in_folder_created_default() -> Case[FolderSummary]:
    return Case.branch_result(CREATED, FolderSummary(id=5001, name='Meridian Folder'))

setattr(create_folder_in_folder_created_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_folder_updated(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_folder_updated, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_folder_not_found(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_folder_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_folder_provider_rejected(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_folder_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_folder_invalid_response(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_folder_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_folder_defect(value: FolderSummary, failure: Failure | None = None) -> Case[FolderSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_folder_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[FolderSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_folder_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_folder_updated_default() -> Case[FolderSummary]:
    return Case.branch_result(UPDATED, FolderSummary(id=5001, name='Meridian Folder'))

setattr(update_folder_updated_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_folder_deleted(value: DeleteFolderOutput, failure: Failure | None = None) -> Case[DeleteFolderOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_folder_deleted, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_folder_not_found(value: DeleteFolderOutput, failure: Failure | None = None) -> Case[DeleteFolderOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_folder_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_folder_provider_rejected(value: DeleteFolderOutput, failure: Failure | None = None) -> Case[DeleteFolderOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_folder_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_folder_invalid_response(value: DeleteFolderOutput, failure: Failure | None = None) -> Case[DeleteFolderOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_folder_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_folder_defect(value: DeleteFolderOutput, failure: Failure | None = None) -> Case[DeleteFolderOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_folder_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteFolderOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_folder_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_folder_deleted_default() -> Case[DeleteFolderOutput]:
    return Case.branch_result(DELETED, DeleteFolderOutput(folder_id=5001))

setattr(delete_folder_deleted_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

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

def create_workspace_created(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_workspace_created, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_workspace_provider_rejected(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_workspace_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_workspace_uncertain(value: WorkspaceSummary, failure: Failure) -> Case[WorkspaceSummary]:
    return Case.uncertain(value, failure)

setattr(create_workspace_uncertain, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_workspace_defect(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_workspace_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_workspace_retry(failure: Failure, after_seconds: float = 0) -> Case[WorkspaceSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_workspace_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def create_workspace_created_default() -> Case[WorkspaceSummary]:
    return Case.branch_result(CREATED, WorkspaceSummary(id=4001, name='Meridian Workspace'))

setattr(create_workspace_created_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_workspace_updated(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_workspace_updated, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_workspace_not_found(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_workspace_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_workspace_provider_rejected(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_workspace_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_workspace_invalid_response(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_workspace_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_workspace_defect(value: WorkspaceSummary, failure: Failure | None = None) -> Case[WorkspaceSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_workspace_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_workspace_retry(failure: Failure, after_seconds: float = 0) -> Case[WorkspaceSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_workspace_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def update_workspace_updated_default() -> Case[WorkspaceSummary]:
    return Case.branch_result(UPDATED, WorkspaceSummary(id=4001, name='Meridian Workspace'))

setattr(update_workspace_updated_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_workspace_deleted(value: DeleteWorkspaceOutput, failure: Failure | None = None) -> Case[DeleteWorkspaceOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_workspace_deleted, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_workspace_not_found(value: DeleteWorkspaceOutput, failure: Failure | None = None) -> Case[DeleteWorkspaceOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_workspace_not_found, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_workspace_provider_rejected(value: DeleteWorkspaceOutput, failure: Failure | None = None) -> Case[DeleteWorkspaceOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_workspace_provider_rejected, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_workspace_invalid_response(value: DeleteWorkspaceOutput, failure: Failure | None = None) -> Case[DeleteWorkspaceOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_workspace_invalid_response, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_workspace_defect(value: DeleteWorkspaceOutput, failure: Failure | None = None) -> Case[DeleteWorkspaceOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_workspace_defect, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_workspace_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteWorkspaceOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_workspace_retry, '__module__', "dex_connectors.smartsheet.smartsheetmock")

def delete_workspace_deleted_default() -> Case[DeleteWorkspaceOutput]:
    return Case.branch_result(DELETED, DeleteWorkspaceOutput(workspace_id=4001))

setattr(delete_workspace_deleted_default, '__module__', "dex_connectors.smartsheet.smartsheetmock")


class Mock:

    def __init__(self, connection_name: str = "smartsheet") -> None:
        self.list_sheets_script: Query[ListSheetsInput, SheetPage] = Query(LIST_SHEETS_DEFINITION)
        self.list_sheets_script.default(list_sheets_default_answer())
        self.get_sheet_script: Query[GetSheetInput, Sheet] = Query(GET_SHEET_DEFINITION)
        self.get_sheet_script.default(get_sheet_default_answer())
        self.get_row_script: Query[GetRowInput, SheetRow] = Query(GET_ROW_DEFINITION)
        self.get_row_script.default(get_row_found_default())
        self.add_row_script: Mutation[AddRowInput, SheetRow] = Mutation(ADD_ROW_DEFINITION)
        self.add_row_script.default(add_row_added_default())
        self.update_row_script: Mutation[UpdateRowInput, SheetRow] = Mutation(UPDATE_ROW_DEFINITION)
        self.update_row_script.default(update_row_updated_default())
        self.delete_row_script: Mutation[DeleteRowInput, DeleteRowOutput] = Mutation(DELETE_ROW_DEFINITION)
        self.delete_row_script.default(delete_row_deleted_default())
        self.create_sheet_in_workspace_script: Mutation[CreateSheetInWorkspaceInput, SheetSummary] = Mutation(CREATE_SHEET_IN_WORKSPACE_DEFINITION)
        self.create_sheet_in_workspace_script.default(create_sheet_in_workspace_created_default())
        self.create_sheet_in_folder_script: Mutation[CreateSheetInFolderInput, SheetSummary] = Mutation(CREATE_SHEET_IN_FOLDER_DEFINITION)
        self.create_sheet_in_folder_script.default(create_sheet_in_folder_created_default())
        self.update_sheet_script: Mutation[UpdateSheetInput, SheetSummary] = Mutation(UPDATE_SHEET_DEFINITION)
        self.update_sheet_script.default(update_sheet_updated_default())
        self.delete_sheet_script: Mutation[DeleteSheetInput, DeleteSheetOutput] = Mutation(DELETE_SHEET_DEFINITION)
        self.delete_sheet_script.default(delete_sheet_deleted_default())
        self.list_columns_script: Query[ListColumnsInput, ColumnPage] = Query(LIST_COLUMNS_DEFINITION)
        self.list_columns_script.default(list_columns_listed_default())
        self.get_column_script: Query[GetColumnInput, ColumnSummary] = Query(GET_COLUMN_DEFINITION)
        self.get_column_script.default(get_column_found_default())
        self.add_column_script: Mutation[AddColumnInput, ColumnSummary] = Mutation(ADD_COLUMN_DEFINITION)
        self.add_column_script.default(add_column_added_default())
        self.update_column_script: Mutation[UpdateColumnInput, ColumnSummary] = Mutation(UPDATE_COLUMN_DEFINITION)
        self.update_column_script.default(update_column_updated_default())
        self.delete_column_script: Mutation[DeleteColumnInput, DeleteColumnOutput] = Mutation(DELETE_COLUMN_DEFINITION)
        self.delete_column_script.default(delete_column_deleted_default())
        self.get_folder_script: Query[GetFolderInput, FolderSummary] = Query(GET_FOLDER_DEFINITION)
        self.get_folder_script.default(get_folder_found_default())
        self.create_folder_in_workspace_script: Mutation[CreateFolderInWorkspaceInput, FolderSummary] = Mutation(CREATE_FOLDER_IN_WORKSPACE_DEFINITION)
        self.create_folder_in_workspace_script.default(create_folder_in_workspace_created_default())
        self.create_folder_in_folder_script: Mutation[CreateFolderInFolderInput, FolderSummary] = Mutation(CREATE_FOLDER_IN_FOLDER_DEFINITION)
        self.create_folder_in_folder_script.default(create_folder_in_folder_created_default())
        self.update_folder_script: Mutation[UpdateFolderInput, FolderSummary] = Mutation(UPDATE_FOLDER_DEFINITION)
        self.update_folder_script.default(update_folder_updated_default())
        self.delete_folder_script: Mutation[DeleteFolderInput, DeleteFolderOutput] = Mutation(DELETE_FOLDER_DEFINITION)
        self.delete_folder_script.default(delete_folder_deleted_default())
        self.list_workspaces_script: Query[ListWorkspacesInput, WorkspacePage] = Query(LIST_WORKSPACES_DEFINITION)
        self.list_workspaces_script.default(list_workspaces_listed_default())
        self.get_workspace_script: Query[GetWorkspaceInput, WorkspaceSummary] = Query(GET_WORKSPACE_DEFINITION)
        self.get_workspace_script.default(get_workspace_found_default())
        self.create_workspace_script: Mutation[CreateWorkspaceInput, WorkspaceSummary] = Mutation(CREATE_WORKSPACE_DEFINITION)
        self.create_workspace_script.default(create_workspace_created_default())
        self.update_workspace_script: Mutation[UpdateWorkspaceInput, WorkspaceSummary] = Mutation(UPDATE_WORKSPACE_DEFINITION)
        self.update_workspace_script.default(update_workspace_updated_default())
        self.delete_workspace_script: Mutation[DeleteWorkspaceInput, DeleteWorkspaceOutput] = Mutation(DELETE_WORKSPACE_DEFINITION)
        self.delete_workspace_script.default(delete_workspace_deleted_default())
        self._connection = new_connection_with_operations(
            list_sheets=self.list_sheets_script,
            get_sheet=self.get_sheet_script,
            get_row=self.get_row_script,
            add_row=self.add_row_script,
            update_row=self.update_row_script,
            delete_row=self.delete_row_script,
            create_sheet_in_workspace=self.create_sheet_in_workspace_script,
            create_sheet_in_folder=self.create_sheet_in_folder_script,
            update_sheet=self.update_sheet_script,
            delete_sheet=self.delete_sheet_script,
            list_columns=self.list_columns_script,
            get_column=self.get_column_script,
            add_column=self.add_column_script,
            update_column=self.update_column_script,
            delete_column=self.delete_column_script,
            get_folder=self.get_folder_script,
            create_folder_in_workspace=self.create_folder_in_workspace_script,
            create_folder_in_folder=self.create_folder_in_folder_script,
            update_folder=self.update_folder_script,
            delete_folder=self.delete_folder_script,
            list_workspaces=self.list_workspaces_script,
            get_workspace=self.get_workspace_script,
            create_workspace=self.create_workspace_script,
            update_workspace=self.update_workspace_script,
            delete_workspace=self.delete_workspace_script,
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
    "add_row_added",
    "add_row_provider_rejected",
    "add_row_uncertain",
    "add_row_defect",
    "add_row_retry",
    "add_row_added_default",
    "update_row_updated",
    "update_row_not_found",
    "update_row_provider_rejected",
    "update_row_invalid_response",
    "update_row_defect",
    "update_row_retry",
    "update_row_updated_default",
    "delete_row_deleted",
    "delete_row_not_found",
    "delete_row_provider_rejected",
    "delete_row_invalid_response",
    "delete_row_defect",
    "delete_row_retry",
    "delete_row_deleted_default",
    "create_sheet_in_workspace_created",
    "create_sheet_in_workspace_provider_rejected",
    "create_sheet_in_workspace_uncertain",
    "create_sheet_in_workspace_defect",
    "create_sheet_in_workspace_retry",
    "create_sheet_in_workspace_created_default",
    "create_sheet_in_folder_created",
    "create_sheet_in_folder_provider_rejected",
    "create_sheet_in_folder_uncertain",
    "create_sheet_in_folder_defect",
    "create_sheet_in_folder_retry",
    "create_sheet_in_folder_created_default",
    "update_sheet_updated",
    "update_sheet_not_found",
    "update_sheet_provider_rejected",
    "update_sheet_invalid_response",
    "update_sheet_defect",
    "update_sheet_retry",
    "update_sheet_updated_default",
    "delete_sheet_deleted",
    "delete_sheet_not_found",
    "delete_sheet_provider_rejected",
    "delete_sheet_invalid_response",
    "delete_sheet_defect",
    "delete_sheet_retry",
    "delete_sheet_deleted_default",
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
    "add_column_added",
    "add_column_provider_rejected",
    "add_column_uncertain",
    "add_column_defect",
    "add_column_retry",
    "add_column_added_default",
    "update_column_updated",
    "update_column_not_found",
    "update_column_provider_rejected",
    "update_column_invalid_response",
    "update_column_defect",
    "update_column_retry",
    "update_column_updated_default",
    "delete_column_deleted",
    "delete_column_not_found",
    "delete_column_provider_rejected",
    "delete_column_invalid_response",
    "delete_column_defect",
    "delete_column_retry",
    "delete_column_deleted_default",
    "get_folder_found",
    "get_folder_not_found",
    "get_folder_provider_rejected",
    "get_folder_invalid_response",
    "get_folder_defect",
    "get_folder_retry",
    "get_folder_found_default",
    "create_folder_in_workspace_created",
    "create_folder_in_workspace_provider_rejected",
    "create_folder_in_workspace_uncertain",
    "create_folder_in_workspace_defect",
    "create_folder_in_workspace_retry",
    "create_folder_in_workspace_created_default",
    "create_folder_in_folder_created",
    "create_folder_in_folder_provider_rejected",
    "create_folder_in_folder_uncertain",
    "create_folder_in_folder_defect",
    "create_folder_in_folder_retry",
    "create_folder_in_folder_created_default",
    "update_folder_updated",
    "update_folder_not_found",
    "update_folder_provider_rejected",
    "update_folder_invalid_response",
    "update_folder_defect",
    "update_folder_retry",
    "update_folder_updated_default",
    "delete_folder_deleted",
    "delete_folder_not_found",
    "delete_folder_provider_rejected",
    "delete_folder_invalid_response",
    "delete_folder_defect",
    "delete_folder_retry",
    "delete_folder_deleted_default",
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
    "create_workspace_created",
    "create_workspace_provider_rejected",
    "create_workspace_uncertain",
    "create_workspace_defect",
    "create_workspace_retry",
    "create_workspace_created_default",
    "update_workspace_updated",
    "update_workspace_not_found",
    "update_workspace_provider_rejected",
    "update_workspace_invalid_response",
    "update_workspace_defect",
    "update_workspace_retry",
    "update_workspace_updated_default",
    "delete_workspace_deleted",
    "delete_workspace_not_found",
    "delete_workspace_provider_rejected",
    "delete_workspace_invalid_response",
    "delete_workspace_defect",
    "delete_workspace_retry",
    "delete_workspace_deleted_default",
]
