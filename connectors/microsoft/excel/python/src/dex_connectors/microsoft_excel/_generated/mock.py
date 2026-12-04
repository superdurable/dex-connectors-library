# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AppendTableRowsInput, AppendTableRowsOutput, CreateWorksheetInput, CreateWorksheetOutput, FindTableRowInput, FindTableRowOutput, GetTableRowsInput, GetTableRowsOutput, GetValuesInput, GetValuesOutput, ListTableColumnsInput, ListTableColumnsOutput, ListWorkbooksInput, ListWorkbooksOutput, ListWorksheetsInput, ListWorksheetsOutput, TableColumn, TableRow, UpdateValuesInput, UpdateValuesOutput, WorkbookItem, Worksheet
from .definitions import CONNECTOR_ID, PROVIDER, APPENDED, APPEND_TABLE_ROWS_DEFINITION, COLUMNS_MISMATCH, CREATED, CREATE_WORKSHEET_DEFINITION, DEFECT, FIND_TABLE_ROW_DEFINITION, FOUND, GET_TABLE_ROWS_DEFINITION, GET_VALUES_DEFINITION, INVALID_RESPONSE, LISTED, LIST_TABLE_COLUMNS_DEFINITION, LIST_WORKBOOKS_DEFINITION, LIST_WORKSHEETS_DEFINITION, NAME_CONFLICT, NOT_FOUND, PROVIDER_REJECTED, READ, TOO_LARGE, UNCERTAIN, UPDATED, UPDATE_VALUES_DEFINITION

def get_table_rows_read(value: GetTableRowsOutput, failure: Failure | None = None) -> Case[GetTableRowsOutput]:
    return Case.branch_result(READ, value, failure)

setattr(get_table_rows_read, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_not_found(value: GetTableRowsOutput, failure: Failure | None = None) -> Case[GetTableRowsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_table_rows_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_too_large(value: GetTableRowsOutput, failure: Failure | None = None) -> Case[GetTableRowsOutput]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(get_table_rows_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_provider_rejected(value: GetTableRowsOutput, failure: Failure | None = None) -> Case[GetTableRowsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_table_rows_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_invalid_response(value: GetTableRowsOutput, failure: Failure | None = None) -> Case[GetTableRowsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_table_rows_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_defect(value: GetTableRowsOutput, failure: Failure | None = None) -> Case[GetTableRowsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_table_rows_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_retry(failure: Failure, after_seconds: float = 0) -> Case[GetTableRowsOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_table_rows_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_approval_policy_rows() -> Case[GetTableRowsOutput]:
    return Case.branch_result(READ, GetTableRowsOutput(columns=('Category', 'MaxAutoApproveUsd', 'Approver'), rows=(TableRow(index=0, values={'Category': 'travel', 'MaxAutoApproveUsd': 500, 'Approver': 'lead@contoso.com'}), TableRow(index=1, values={'Category': 'hardware', 'MaxAutoApproveUsd': 1500, 'Approver': 'it@contoso.com'}))))

setattr(get_table_rows_approval_policy_rows, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_policy_table_missing() -> Case[GetTableRowsOutput]:
    return Case.branch_result(NOT_FOUND, GetTableRowsOutput(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getTableRows", "Workbook or table was not found or is not visible to the connection."))

setattr(get_table_rows_policy_table_missing, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_policy_table_too_large() -> Case[GetTableRowsOutput]:
    return Case.branch_result(TOO_LARGE, GetTableRowsOutput(), Failure(FailureKind.RESPONSE_TOO_LARGE, CONNECTOR_ID, "getTableRows", "Table holds more cells than the configured cell limit."))

setattr(get_table_rows_policy_table_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_table_rows_policy_read_forbidden() -> Case[GetTableRowsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, GetTableRowsOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getTableRows", "Provider rejected the policy table read."))

setattr(get_table_rows_policy_read_forbidden, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_read(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(READ, value, failure)

setattr(get_values_read, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_not_found(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_values_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_too_large(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(get_values_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_provider_rejected(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_values_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_invalid_response(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_values_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_defect(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_values_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_retry(failure: Failure, after_seconds: float = 0) -> Case[GetValuesOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_values_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_approved_summary() -> Case[GetValuesOutput]:
    return Case.branch_result(READ, GetValuesOutput(address='Summary!A2:E2', row_count=1, column_count=5, values=(('REQ-1001', 'Travel', 420, 'approved', '2026-10-26T10:00:00Z'),), text=(('REQ-1001', 'Travel', '420', 'approved', '2026-10-26T10:00:00Z'),)))

setattr(get_values_approved_summary, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_summary_worksheet_missing() -> Case[GetValuesOutput]:
    return Case.branch_result(NOT_FOUND, GetValuesOutput(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getValues", "Workbook or worksheet was not found or is not visible to the connection."))

setattr(get_values_summary_worksheet_missing, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_summary_response_too_large() -> Case[GetValuesOutput]:
    return Case.branch_result(TOO_LARGE, GetValuesOutput(), Failure(FailureKind.RESPONSE_TOO_LARGE, CONNECTOR_ID, "getValues", "Provider response exceeds the configured response limit."))

setattr(get_values_summary_response_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def get_values_summary_read_forbidden() -> Case[GetValuesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, GetValuesOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getValues", "Provider rejected the summary read."))

setattr(get_values_summary_read_forbidden, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_updated(value: UpdateValuesOutput, failure: Failure | None = None) -> Case[UpdateValuesOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_values_updated, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_not_found(value: UpdateValuesOutput, failure: Failure | None = None) -> Case[UpdateValuesOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_values_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_provider_rejected(value: UpdateValuesOutput, failure: Failure | None = None) -> Case[UpdateValuesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_values_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_defect(value: UpdateValuesOutput, failure: Failure | None = None) -> Case[UpdateValuesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_values_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdateValuesOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_values_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_approved_summary_written() -> Case[UpdateValuesOutput]:
    return Case.branch_result(UPDATED, UpdateValuesOutput(address='Summary!A2:E2', row_count=1, column_count=5))

setattr(update_values_approved_summary_written, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_summary_write_missing() -> Case[UpdateValuesOutput]:
    return Case.branch_result(NOT_FOUND, UpdateValuesOutput(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "updateValues", "Workbook or worksheet was not found or is not visible to the connection."))

setattr(update_values_summary_write_missing, '__module__', "dex_connectors.microsoft_excel.excelmock")

def update_values_summary_protected() -> Case[UpdateValuesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, UpdateValuesOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "updateValues", "Provider rejected the write."))

setattr(update_values_summary_protected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_appended(value: AppendTableRowsOutput, failure: Failure | None = None) -> Case[AppendTableRowsOutput]:
    return Case.branch_result(APPENDED, value, failure)

setattr(append_table_rows_appended, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_not_found(value: AppendTableRowsOutput, failure: Failure | None = None) -> Case[AppendTableRowsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(append_table_rows_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_columns_mismatch(value: AppendTableRowsOutput, failure: Failure | None = None) -> Case[AppendTableRowsOutput]:
    return Case.branch_result(COLUMNS_MISMATCH, value, failure)

setattr(append_table_rows_columns_mismatch, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_provider_rejected(value: AppendTableRowsOutput, failure: Failure | None = None) -> Case[AppendTableRowsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(append_table_rows_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_invalid_response(value: AppendTableRowsOutput, failure: Failure | None = None) -> Case[AppendTableRowsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(append_table_rows_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_uncertain(value: AppendTableRowsOutput, failure: Failure) -> Case[AppendTableRowsOutput]:
    return Case.uncertain(value, failure)

setattr(append_table_rows_uncertain, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_defect(value: AppendTableRowsOutput, failure: Failure | None = None) -> Case[AppendTableRowsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(append_table_rows_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_retry(failure: Failure, after_seconds: float = 0) -> Case[AppendTableRowsOutput]:
    return Case.retry(failure, after_seconds)

setattr(append_table_rows_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_approved_decision_logged() -> Case[AppendTableRowsOutput]:
    return Case.branch_result(APPENDED, AppendTableRowsOutput(appended_keys=('REQ-1001',), already_present_keys=()))

setattr(append_table_rows_approved_decision_logged, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_decision_table_missing() -> Case[AppendTableRowsOutput]:
    return Case.branch_result(NOT_FOUND, AppendTableRowsOutput(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "appendTableRows", "Workbook or table was not found or is not visible to the connection."))

setattr(append_table_rows_decision_table_missing, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_decision_columns_mismatch() -> Case[AppendTableRowsOutput]:
    return Case.branch_result(COLUMNS_MISMATCH, AppendTableRowsOutput(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "appendTableRows", "The table has no column with the key column's name."))

setattr(append_table_rows_decision_columns_mismatch, '__module__', "dex_connectors.microsoft_excel.excelmock")

def append_table_rows_decision_append_forbidden() -> Case[AppendTableRowsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, AppendTableRowsOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "appendTableRows", "Provider rejected the append; nothing was written."))

setattr(append_table_rows_decision_append_forbidden, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_listed(value: ListTableColumnsOutput, failure: Failure | None = None) -> Case[ListTableColumnsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_table_columns_listed, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_not_found(value: ListTableColumnsOutput, failure: Failure | None = None) -> Case[ListTableColumnsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_table_columns_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_too_large(value: ListTableColumnsOutput, failure: Failure | None = None) -> Case[ListTableColumnsOutput]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(list_table_columns_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_provider_rejected(value: ListTableColumnsOutput, failure: Failure | None = None) -> Case[ListTableColumnsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_table_columns_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_invalid_response(value: ListTableColumnsOutput, failure: Failure | None = None) -> Case[ListTableColumnsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_table_columns_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_defect(value: ListTableColumnsOutput, failure: Failure | None = None) -> Case[ListTableColumnsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_table_columns_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_retry(failure: Failure, after_seconds: float = 0) -> Case[ListTableColumnsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_table_columns_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_table_columns_policy_columns() -> Case[ListTableColumnsOutput]:
    return Case.branch_result(LISTED, ListTableColumnsOutput(columns=(TableColumn(id='0', index=0, name='Category'), TableColumn(id='1', index=1, name='MaxAutoApproveUsd'), TableColumn(id='2', index=2, name='Approver'))))

setattr(list_table_columns_policy_columns, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_found(value: FindTableRowOutput, failure: Failure | None = None) -> Case[FindTableRowOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(find_table_row_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_not_found(value: FindTableRowOutput, failure: Failure | None = None) -> Case[FindTableRowOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(find_table_row_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_too_large(value: FindTableRowOutput, failure: Failure | None = None) -> Case[FindTableRowOutput]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(find_table_row_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_provider_rejected(value: FindTableRowOutput, failure: Failure | None = None) -> Case[FindTableRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(find_table_row_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_invalid_response(value: FindTableRowOutput, failure: Failure | None = None) -> Case[FindTableRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(find_table_row_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_defect(value: FindTableRowOutput, failure: Failure | None = None) -> Case[FindTableRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(find_table_row_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_retry(failure: Failure, after_seconds: float = 0) -> Case[FindTableRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(find_table_row_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def find_table_row_travel_policy() -> Case[FindTableRowOutput]:
    return Case.branch_result(FOUND, FindTableRowOutput(row=TableRow(index=0, values={'Category': 'travel', 'MaxAutoApproveUsd': 500, 'Approver': 'lead@contoso.com'})))

setattr(find_table_row_travel_policy, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_listed(value: ListWorksheetsOutput, failure: Failure | None = None) -> Case[ListWorksheetsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_worksheets_listed, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_not_found(value: ListWorksheetsOutput, failure: Failure | None = None) -> Case[ListWorksheetsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_worksheets_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_too_large(value: ListWorksheetsOutput, failure: Failure | None = None) -> Case[ListWorksheetsOutput]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(list_worksheets_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_provider_rejected(value: ListWorksheetsOutput, failure: Failure | None = None) -> Case[ListWorksheetsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_worksheets_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_invalid_response(value: ListWorksheetsOutput, failure: Failure | None = None) -> Case[ListWorksheetsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_worksheets_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_defect(value: ListWorksheetsOutput, failure: Failure | None = None) -> Case[ListWorksheetsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_worksheets_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_retry(failure: Failure, after_seconds: float = 0) -> Case[ListWorksheetsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_worksheets_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_worksheets_approval_worksheets() -> Case[ListWorksheetsOutput]:
    return Case.branch_result(LISTED, ListWorksheetsOutput(worksheets=(Worksheet(id='{FC034FA8-F8CC-4D24-9C0A-02A81B7792A0}', name='Policy', position=0, visibility='Visible'), Worksheet(id='{FC034FA8-F8CC-4D24-9C0A-02A81B7792A1}', name='Summary', position=1, visibility='Visible'))))

setattr(list_worksheets_approval_worksheets, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_listed(value: ListWorkbooksOutput, failure: Failure | None = None) -> Case[ListWorkbooksOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_workbooks_listed, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_not_found(value: ListWorkbooksOutput, failure: Failure | None = None) -> Case[ListWorkbooksOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_workbooks_not_found, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_too_large(value: ListWorkbooksOutput, failure: Failure | None = None) -> Case[ListWorkbooksOutput]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(list_workbooks_too_large, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_provider_rejected(value: ListWorkbooksOutput, failure: Failure | None = None) -> Case[ListWorkbooksOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_workbooks_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_invalid_response(value: ListWorkbooksOutput, failure: Failure | None = None) -> Case[ListWorkbooksOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_workbooks_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_defect(value: ListWorkbooksOutput, failure: Failure | None = None) -> Case[ListWorkbooksOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_workbooks_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_retry(failure: Failure, after_seconds: float = 0) -> Case[ListWorkbooksOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_workbooks_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def list_workbooks_approval_workbooks() -> Case[ListWorkbooksOutput]:
    return Case.branch_result(LISTED, ListWorkbooksOutput(workbooks=(WorkbookItem(id='01BYE5RZ6QN3ZWBTUFOFD3GSPGOHDJD36K', name='Approval.xlsx', drive_id='b!driveKey-123_abc'),)))

setattr(list_workbooks_approval_workbooks, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_created(value: CreateWorksheetOutput, failure: Failure | None = None) -> Case[CreateWorksheetOutput]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_worksheet_created, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_name_conflict(value: CreateWorksheetOutput, failure: Failure | None = None) -> Case[CreateWorksheetOutput]:
    return Case.branch_result(NAME_CONFLICT, value, failure)

setattr(create_worksheet_name_conflict, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_provider_rejected(value: CreateWorksheetOutput, failure: Failure | None = None) -> Case[CreateWorksheetOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_worksheet_provider_rejected, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_invalid_response(value: CreateWorksheetOutput, failure: Failure | None = None) -> Case[CreateWorksheetOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_worksheet_invalid_response, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_uncertain(value: CreateWorksheetOutput, failure: Failure) -> Case[CreateWorksheetOutput]:
    return Case.uncertain(value, failure)

setattr(create_worksheet_uncertain, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_defect(value: CreateWorksheetOutput, failure: Failure | None = None) -> Case[CreateWorksheetOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_worksheet_defect, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateWorksheetOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_worksheet_retry, '__module__', "dex_connectors.microsoft_excel.excelmock")

def create_worksheet_audit_worksheet() -> Case[CreateWorksheetOutput]:
    return Case.branch_result(CREATED, CreateWorksheetOutput(worksheet=Worksheet(id='{FC034FA8-F8CC-4D24-9C0A-02A81B7792A2}', name='Audit', position=2, visibility='Visible')))

setattr(create_worksheet_audit_worksheet, '__module__', "dex_connectors.microsoft_excel.excelmock")


class Mock:

    def __init__(self, connection_name: str = "microsoft-excel") -> None:
        self.get_table_rows_script: Query[GetTableRowsInput, GetTableRowsOutput] = Query(GET_TABLE_ROWS_DEFINITION)
        self.get_table_rows_script.default(get_table_rows_approval_policy_rows())
        self.get_values_script: Query[GetValuesInput, GetValuesOutput] = Query(GET_VALUES_DEFINITION)
        self.get_values_script.default(get_values_approved_summary())
        self.update_values_script: Mutation[UpdateValuesInput, UpdateValuesOutput] = Mutation(UPDATE_VALUES_DEFINITION)
        self.update_values_script.default(update_values_approved_summary_written())
        self.append_table_rows_script: Mutation[AppendTableRowsInput, AppendTableRowsOutput] = Mutation(APPEND_TABLE_ROWS_DEFINITION)
        self.append_table_rows_script.default(append_table_rows_approved_decision_logged())
        self.list_table_columns_script: Query[ListTableColumnsInput, ListTableColumnsOutput] = Query(LIST_TABLE_COLUMNS_DEFINITION)
        self.list_table_columns_script.default(list_table_columns_policy_columns())
        self.find_table_row_script: Query[FindTableRowInput, FindTableRowOutput] = Query(FIND_TABLE_ROW_DEFINITION)
        self.find_table_row_script.default(find_table_row_travel_policy())
        self.list_worksheets_script: Query[ListWorksheetsInput, ListWorksheetsOutput] = Query(LIST_WORKSHEETS_DEFINITION)
        self.list_worksheets_script.default(list_worksheets_approval_worksheets())
        self.list_workbooks_script: Query[ListWorkbooksInput, ListWorkbooksOutput] = Query(LIST_WORKBOOKS_DEFINITION)
        self.list_workbooks_script.default(list_workbooks_approval_workbooks())
        self.create_worksheet_script: Mutation[CreateWorksheetInput, CreateWorksheetOutput] = Mutation(CREATE_WORKSHEET_DEFINITION)
        self.create_worksheet_script.default(create_worksheet_audit_worksheet())
        self._connection = new_connection_with_operations(
            get_table_rows=self.get_table_rows_script,
            get_values=self.get_values_script,
            update_values=self.update_values_script,
            append_table_rows=self.append_table_rows_script,
            list_table_columns=self.list_table_columns_script,
            find_table_row=self.find_table_row_script,
            list_worksheets=self.list_worksheets_script,
            list_workbooks=self.list_workbooks_script,
            create_worksheet=self.create_worksheet_script,
            reference=ConnectionRef(PROVIDER, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.microsoft_excel.excelmock")

__all__ = [
    "Mock",
    "get_table_rows_read",
    "get_table_rows_not_found",
    "get_table_rows_too_large",
    "get_table_rows_provider_rejected",
    "get_table_rows_invalid_response",
    "get_table_rows_defect",
    "get_table_rows_retry",
    "get_table_rows_approval_policy_rows",
    "get_table_rows_policy_table_missing",
    "get_table_rows_policy_table_too_large",
    "get_table_rows_policy_read_forbidden",
    "get_values_read",
    "get_values_not_found",
    "get_values_too_large",
    "get_values_provider_rejected",
    "get_values_invalid_response",
    "get_values_defect",
    "get_values_retry",
    "get_values_approved_summary",
    "get_values_summary_worksheet_missing",
    "get_values_summary_response_too_large",
    "get_values_summary_read_forbidden",
    "update_values_updated",
    "update_values_not_found",
    "update_values_provider_rejected",
    "update_values_defect",
    "update_values_retry",
    "update_values_approved_summary_written",
    "update_values_summary_write_missing",
    "update_values_summary_protected",
    "append_table_rows_appended",
    "append_table_rows_not_found",
    "append_table_rows_columns_mismatch",
    "append_table_rows_provider_rejected",
    "append_table_rows_invalid_response",
    "append_table_rows_uncertain",
    "append_table_rows_defect",
    "append_table_rows_retry",
    "append_table_rows_approved_decision_logged",
    "append_table_rows_decision_table_missing",
    "append_table_rows_decision_columns_mismatch",
    "append_table_rows_decision_append_forbidden",
    "list_table_columns_listed",
    "list_table_columns_not_found",
    "list_table_columns_too_large",
    "list_table_columns_provider_rejected",
    "list_table_columns_invalid_response",
    "list_table_columns_defect",
    "list_table_columns_retry",
    "list_table_columns_policy_columns",
    "find_table_row_found",
    "find_table_row_not_found",
    "find_table_row_too_large",
    "find_table_row_provider_rejected",
    "find_table_row_invalid_response",
    "find_table_row_defect",
    "find_table_row_retry",
    "find_table_row_travel_policy",
    "list_worksheets_listed",
    "list_worksheets_not_found",
    "list_worksheets_too_large",
    "list_worksheets_provider_rejected",
    "list_worksheets_invalid_response",
    "list_worksheets_defect",
    "list_worksheets_retry",
    "list_worksheets_approval_worksheets",
    "list_workbooks_listed",
    "list_workbooks_not_found",
    "list_workbooks_too_large",
    "list_workbooks_provider_rejected",
    "list_workbooks_invalid_response",
    "list_workbooks_defect",
    "list_workbooks_retry",
    "list_workbooks_approval_workbooks",
    "create_worksheet_created",
    "create_worksheet_name_conflict",
    "create_worksheet_provider_rejected",
    "create_worksheet_invalid_response",
    "create_worksheet_uncertain",
    "create_worksheet_defect",
    "create_worksheet_retry",
    "create_worksheet_audit_worksheet",
]
