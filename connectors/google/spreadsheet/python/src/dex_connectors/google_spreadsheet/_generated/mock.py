# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AppendRowInput, ClearValuesInput, ClearedValues, CreateSheetInput, CreateSpreadsheetInput, DeleteSheetInput, DeleteSpreadsheetInput, DeletedSheet, DeletedSpreadsheet, FindRowInput, FindRowOutput, GetSpreadsheetInput, GetValuesInput, GetValuesOutput, RowAddedEvent, RowAddedTriggerConfiguration, RowWriteResult, SpreadsheetInfo, SpreadsheetTab, UpdateRowInput, UpsertRowInput, UpsertRowOutput
from .definitions import CONNECTOR_ID, PROVIDER, APPENDED, APPEND_ROW_DEFINITION, CLEARED, CLEAR_VALUES_DEFINITION, CONFLICT, CREATED, CREATE_SHEET_DEFINITION, CREATE_SPREADSHEET_DEFINITION, DEFECT, DELETED, DELETE_SHEET_DEFINITION, DELETE_SPREADSHEET_DEFINITION, FIND_ROW_DEFINITION, FOUND, GET_SPREADSHEET_DEFINITION, GET_VALUES_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, READ, UNCERTAIN, UPDATED, UPDATE_ROW_DEFINITION, UPSERTED, UPSERT_ROW_DEFINITION

def get_values_read(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(READ, value, failure)

setattr(get_values_read, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_not_found(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_values_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_provider_rejected(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_values_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_invalid_response(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_values_invalid_response, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_defect(value: GetValuesOutput, failure: Failure | None = None) -> Case[GetValuesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_values_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_retry(failure: Failure, after_seconds: float = 0) -> Case[GetValuesOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_values_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_contacts_range() -> Case[GetValuesOutput]:
    return Case.branch_result(READ, GetValuesOutput(range='Contacts!A1:C3', major_dimension='ROWS', values=(('email', 'name', 'status'), ('ada@example.test', 'Ada Lovelace', 'active'), ('grace@example.test', 'Grace Hopper', 'pending'))))

setattr(get_values_contacts_range, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_range_not_found() -> Case[GetValuesOutput]:
    return Case.branch_result(NOT_FOUND, GetValuesOutput(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getValues", "The spreadsheet or range was not found."))

setattr(get_values_range_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_values_read_rejected() -> Case[GetValuesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, GetValuesOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getValues", "Google Sheets rejected the range read."))

setattr(get_values_read_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_found(value: FindRowOutput, failure: Failure | None = None) -> Case[FindRowOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(find_row_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_not_found(value: FindRowOutput, failure: Failure | None = None) -> Case[FindRowOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(find_row_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_conflict(value: FindRowOutput, failure: Failure | None = None) -> Case[FindRowOutput]:
    return Case.branch_result(CONFLICT, value, failure)

setattr(find_row_conflict, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_provider_rejected(value: FindRowOutput, failure: Failure | None = None) -> Case[FindRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(find_row_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_invalid_response(value: FindRowOutput, failure: Failure | None = None) -> Case[FindRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(find_row_invalid_response, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_defect(value: FindRowOutput, failure: Failure | None = None) -> Case[FindRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(find_row_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_retry(failure: Failure, after_seconds: float = 0) -> Case[FindRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(find_row_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_contact_found() -> Case[FindRowOutput]:
    return Case.branch_result(FOUND, FindRowOutput(row_number=2, values={'email': 'ada@example.test', 'name': 'Ada Lovelace', 'status': 'active'}))

setattr(find_row_contact_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_contact_not_found() -> Case[FindRowOutput]:
    return Case.branch_result(NOT_FOUND, FindRowOutput())

setattr(find_row_contact_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_duplicate_contacts() -> Case[FindRowOutput]:
    return Case.branch_result(CONFLICT, FindRowOutput(conflicting_rows=(2, 4)), Failure(FailureKind.CONFLICT, CONNECTOR_ID, "findRow", "More than one contact row has the requested email key."))

setattr(find_row_duplicate_contacts, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def find_row_find_rejected() -> Case[FindRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, FindRowOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "findRow", "Google Sheets rejected the row lookup."))

setattr(find_row_find_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_upserted(value: UpsertRowOutput, failure: Failure | None = None) -> Case[UpsertRowOutput]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_row_upserted, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_conflict(value: UpsertRowOutput, failure: Failure | None = None) -> Case[UpsertRowOutput]:
    return Case.branch_result(CONFLICT, value, failure)

setattr(upsert_row_conflict, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_provider_rejected(value: UpsertRowOutput, failure: Failure | None = None) -> Case[UpsertRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_row_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_invalid_response(value: UpsertRowOutput, failure: Failure | None = None) -> Case[UpsertRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_row_invalid_response, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_uncertain(value: UpsertRowOutput, failure: Failure) -> Case[UpsertRowOutput]:
    return Case.uncertain(value, failure)

setattr(upsert_row_uncertain, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_defect(value: UpsertRowOutput, failure: Failure | None = None) -> Case[UpsertRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_row_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_retry(failure: Failure, after_seconds: float = 0) -> Case[UpsertRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(upsert_row_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_contact_upserted() -> Case[UpsertRowOutput]:
    return Case.branch_result(UPSERTED, UpsertRowOutput(action='updated', row_number=2, updated_range='Contacts!A2:C2'))

setattr(upsert_row_contact_upserted, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_duplicate_key() -> Case[UpsertRowOutput]:
    return Case.branch_result(CONFLICT, UpsertRowOutput(), Failure(FailureKind.CONFLICT, CONNECTOR_ID, "upsertRow", "More than one contact row has the requested email key."))

setattr(upsert_row_duplicate_key, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def upsert_row_write_rejected() -> Case[UpsertRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, UpsertRowOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "upsertRow", "Google Sheets rejected the contact upsert."))

setattr(upsert_row_write_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_spreadsheet_found(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_spreadsheet_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_spreadsheet_not_found(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_spreadsheet_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_spreadsheet_provider_rejected(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_spreadsheet_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_spreadsheet_invalid_response(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_spreadsheet_invalid_response, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_spreadsheet_defect(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_spreadsheet_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_spreadsheet_retry(failure: Failure, after_seconds: float = 0) -> Case[SpreadsheetInfo]:
    return Case.retry(failure, after_seconds)

setattr(get_spreadsheet_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def get_spreadsheet_found_default() -> Case[SpreadsheetInfo]:
    return Case.branch_result(FOUND, SpreadsheetInfo(spreadsheet_id='sample-spreadsheet', title='Contacts', sheets=(SpreadsheetTab(sheet_id=1, title='Contacts'),)))

setattr(get_spreadsheet_found_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_spreadsheet_created(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_spreadsheet_created, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_spreadsheet_provider_rejected(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_spreadsheet_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_spreadsheet_uncertain(value: SpreadsheetInfo, failure: Failure) -> Case[SpreadsheetInfo]:
    return Case.uncertain(value, failure)

setattr(create_spreadsheet_uncertain, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_spreadsheet_defect(value: SpreadsheetInfo, failure: Failure | None = None) -> Case[SpreadsheetInfo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_spreadsheet_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_spreadsheet_retry(failure: Failure, after_seconds: float = 0) -> Case[SpreadsheetInfo]:
    return Case.retry(failure, after_seconds)

setattr(create_spreadsheet_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_spreadsheet_created_default() -> Case[SpreadsheetInfo]:
    return Case.branch_result(CREATED, SpreadsheetInfo(spreadsheet_id='sample-spreadsheet', title='Contacts', sheets=(SpreadsheetTab(sheet_id=1, title='Sheet1'),)))

setattr(create_spreadsheet_created_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_spreadsheet_deleted(value: DeletedSpreadsheet, failure: Failure | None = None) -> Case[DeletedSpreadsheet]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_spreadsheet_deleted, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_spreadsheet_provider_rejected(value: DeletedSpreadsheet, failure: Failure | None = None) -> Case[DeletedSpreadsheet]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_spreadsheet_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_spreadsheet_defect(value: DeletedSpreadsheet, failure: Failure | None = None) -> Case[DeletedSpreadsheet]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_spreadsheet_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_spreadsheet_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSpreadsheet]:
    return Case.retry(failure, after_seconds)

setattr(delete_spreadsheet_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_spreadsheet_deleted_default() -> Case[DeletedSpreadsheet]:
    return Case.branch_result(DELETED, DeletedSpreadsheet(spreadsheet_id='sample-spreadsheet'))

setattr(delete_spreadsheet_deleted_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_sheet_created(value: SpreadsheetTab, failure: Failure | None = None) -> Case[SpreadsheetTab]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_sheet_created, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_sheet_not_found(value: SpreadsheetTab, failure: Failure | None = None) -> Case[SpreadsheetTab]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_sheet_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_sheet_provider_rejected(value: SpreadsheetTab, failure: Failure | None = None) -> Case[SpreadsheetTab]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_sheet_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_sheet_invalid_response(value: SpreadsheetTab, failure: Failure | None = None) -> Case[SpreadsheetTab]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_sheet_invalid_response, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_sheet_defect(value: SpreadsheetTab, failure: Failure | None = None) -> Case[SpreadsheetTab]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_sheet_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_sheet_retry(failure: Failure, after_seconds: float = 0) -> Case[SpreadsheetTab]:
    return Case.retry(failure, after_seconds)

setattr(create_sheet_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def create_sheet_created_default() -> Case[SpreadsheetTab]:
    return Case.branch_result(CREATED, SpreadsheetTab(sheet_id=1, title='Contacts'))

setattr(create_sheet_created_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_sheet_deleted(value: DeletedSheet, failure: Failure | None = None) -> Case[DeletedSheet]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_sheet_deleted, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_sheet_not_found(value: DeletedSheet, failure: Failure | None = None) -> Case[DeletedSheet]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_sheet_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_sheet_provider_rejected(value: DeletedSheet, failure: Failure | None = None) -> Case[DeletedSheet]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_sheet_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_sheet_defect(value: DeletedSheet, failure: Failure | None = None) -> Case[DeletedSheet]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_sheet_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_sheet_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSheet]:
    return Case.retry(failure, after_seconds)

setattr(delete_sheet_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def delete_sheet_deleted_default() -> Case[DeletedSheet]:
    return Case.branch_result(DELETED, DeletedSheet(spreadsheet_id='sample-spreadsheet', sheet_id=1))

setattr(delete_sheet_deleted_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def clear_values_cleared(value: ClearedValues, failure: Failure | None = None) -> Case[ClearedValues]:
    return Case.branch_result(CLEARED, value, failure)

setattr(clear_values_cleared, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def clear_values_not_found(value: ClearedValues, failure: Failure | None = None) -> Case[ClearedValues]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(clear_values_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def clear_values_provider_rejected(value: ClearedValues, failure: Failure | None = None) -> Case[ClearedValues]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(clear_values_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def clear_values_invalid_response(value: ClearedValues, failure: Failure | None = None) -> Case[ClearedValues]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(clear_values_invalid_response, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def clear_values_defect(value: ClearedValues, failure: Failure | None = None) -> Case[ClearedValues]:
    return Case.branch_result(DEFECT, value, failure)

setattr(clear_values_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def clear_values_retry(failure: Failure, after_seconds: float = 0) -> Case[ClearedValues]:
    return Case.retry(failure, after_seconds)

setattr(clear_values_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def clear_values_cleared_default() -> Case[ClearedValues]:
    return Case.branch_result(CLEARED, ClearedValues(spreadsheet_id='sample-spreadsheet', cleared_range='Contacts!A2:C3'))

setattr(clear_values_cleared_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_appended(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(APPENDED, value, failure)

setattr(append_row_appended, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_not_found(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(append_row_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_provider_rejected(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(append_row_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_invalid_response(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(append_row_invalid_response, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_uncertain(value: RowWriteResult, failure: Failure) -> Case[RowWriteResult]:
    return Case.uncertain(value, failure)

setattr(append_row_uncertain, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_defect(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(append_row_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_retry(failure: Failure, after_seconds: float = 0) -> Case[RowWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(append_row_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def append_row_appended_default() -> Case[RowWriteResult]:
    return Case.branch_result(APPENDED, RowWriteResult(row_number=2, updated_range='Contacts!A2:C2'))

setattr(append_row_appended_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def update_row_updated(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_row_updated, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def update_row_not_found(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_row_not_found, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def update_row_provider_rejected(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_row_provider_rejected, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def update_row_defect(value: RowWriteResult, failure: Failure | None = None) -> Case[RowWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_row_defect, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def update_row_retry(failure: Failure, after_seconds: float = 0) -> Case[RowWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_row_retry, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

def update_row_updated_default() -> Case[RowWriteResult]:
    return Case.branch_result(UPDATED, RowWriteResult(row_number=2, updated_range='Contacts!A2:C2'))

setattr(update_row_updated_default, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")


class Mock:

    def __init__(self, connection_name: str = "google-sheets") -> None:
        self.get_values_script: Query[GetValuesInput, GetValuesOutput] = Query(GET_VALUES_DEFINITION)
        self.get_values_script.default(get_values_contacts_range())
        self.find_row_script: Query[FindRowInput, FindRowOutput] = Query(FIND_ROW_DEFINITION)
        self.find_row_script.default(find_row_contact_found())
        self.upsert_row_script: Mutation[UpsertRowInput, UpsertRowOutput] = Mutation(UPSERT_ROW_DEFINITION)
        self.upsert_row_script.default(upsert_row_contact_upserted())
        self.get_spreadsheet_script: Query[GetSpreadsheetInput, SpreadsheetInfo] = Query(GET_SPREADSHEET_DEFINITION)
        self.get_spreadsheet_script.default(get_spreadsheet_found_default())
        self.create_spreadsheet_script: Mutation[CreateSpreadsheetInput, SpreadsheetInfo] = Mutation(CREATE_SPREADSHEET_DEFINITION)
        self.create_spreadsheet_script.default(create_spreadsheet_created_default())
        self.delete_spreadsheet_script: Mutation[DeleteSpreadsheetInput, DeletedSpreadsheet] = Mutation(DELETE_SPREADSHEET_DEFINITION)
        self.delete_spreadsheet_script.default(delete_spreadsheet_deleted_default())
        self.create_sheet_script: Mutation[CreateSheetInput, SpreadsheetTab] = Mutation(CREATE_SHEET_DEFINITION)
        self.create_sheet_script.default(create_sheet_created_default())
        self.delete_sheet_script: Mutation[DeleteSheetInput, DeletedSheet] = Mutation(DELETE_SHEET_DEFINITION)
        self.delete_sheet_script.default(delete_sheet_deleted_default())
        self.clear_values_script: Mutation[ClearValuesInput, ClearedValues] = Mutation(CLEAR_VALUES_DEFINITION)
        self.clear_values_script.default(clear_values_cleared_default())
        self.append_row_script: Mutation[AppendRowInput, RowWriteResult] = Mutation(APPEND_ROW_DEFINITION)
        self.append_row_script.default(append_row_appended_default())
        self.update_row_script: Mutation[UpdateRowInput, RowWriteResult] = Mutation(UPDATE_ROW_DEFINITION)
        self.update_row_script.default(update_row_updated_default())
        self._connection = new_connection_with_operations(
            get_values=self.get_values_script,
            find_row=self.find_row_script,
            upsert_row=self.upsert_row_script,
            get_spreadsheet=self.get_spreadsheet_script,
            create_spreadsheet=self.create_spreadsheet_script,
            delete_spreadsheet=self.delete_spreadsheet_script,
            create_sheet=self.create_sheet_script,
            delete_sheet=self.delete_sheet_script,
            clear_values=self.clear_values_script,
            append_row=self.append_row_script,
            update_row=self.update_row_script,
            reference=ConnectionRef(PROVIDER, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_spreadsheet.spreadsheetmock")

__all__ = [
    "Mock",
    "get_values_read",
    "get_values_not_found",
    "get_values_provider_rejected",
    "get_values_invalid_response",
    "get_values_defect",
    "get_values_retry",
    "get_values_contacts_range",
    "get_values_range_not_found",
    "get_values_read_rejected",
    "find_row_found",
    "find_row_not_found",
    "find_row_conflict",
    "find_row_provider_rejected",
    "find_row_invalid_response",
    "find_row_defect",
    "find_row_retry",
    "find_row_contact_found",
    "find_row_contact_not_found",
    "find_row_duplicate_contacts",
    "find_row_find_rejected",
    "upsert_row_upserted",
    "upsert_row_conflict",
    "upsert_row_provider_rejected",
    "upsert_row_invalid_response",
    "upsert_row_uncertain",
    "upsert_row_defect",
    "upsert_row_retry",
    "upsert_row_contact_upserted",
    "upsert_row_duplicate_key",
    "upsert_row_write_rejected",
    "get_spreadsheet_found",
    "get_spreadsheet_not_found",
    "get_spreadsheet_provider_rejected",
    "get_spreadsheet_invalid_response",
    "get_spreadsheet_defect",
    "get_spreadsheet_retry",
    "get_spreadsheet_found_default",
    "create_spreadsheet_created",
    "create_spreadsheet_provider_rejected",
    "create_spreadsheet_uncertain",
    "create_spreadsheet_defect",
    "create_spreadsheet_retry",
    "create_spreadsheet_created_default",
    "delete_spreadsheet_deleted",
    "delete_spreadsheet_provider_rejected",
    "delete_spreadsheet_defect",
    "delete_spreadsheet_retry",
    "delete_spreadsheet_deleted_default",
    "create_sheet_created",
    "create_sheet_not_found",
    "create_sheet_provider_rejected",
    "create_sheet_invalid_response",
    "create_sheet_defect",
    "create_sheet_retry",
    "create_sheet_created_default",
    "delete_sheet_deleted",
    "delete_sheet_not_found",
    "delete_sheet_provider_rejected",
    "delete_sheet_defect",
    "delete_sheet_retry",
    "delete_sheet_deleted_default",
    "clear_values_cleared",
    "clear_values_not_found",
    "clear_values_provider_rejected",
    "clear_values_invalid_response",
    "clear_values_defect",
    "clear_values_retry",
    "clear_values_cleared_default",
    "append_row_appended",
    "append_row_not_found",
    "append_row_provider_rejected",
    "append_row_invalid_response",
    "append_row_uncertain",
    "append_row_defect",
    "append_row_retry",
    "append_row_appended_default",
    "update_row_updated",
    "update_row_not_found",
    "update_row_provider_rejected",
    "update_row_defect",
    "update_row_retry",
    "update_row_updated_default",
]
