# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateRowInput, CreateRowOutput, DeleteRowInput, DeleteRowOutput, GetRowInput, GetRowOutput, SelectRowsInput, SelectRowsOutput, UpdateRowInput, UpdateRowOutput, UpsertRowsInput, UpsertRowsOutput
from .definitions import CONNECTOR_ID, CREATED, CREATE_ROW_DEFINITION, DEFECT, DELETED, DELETE_ROW_DEFINITION, FOUND, GET_ROW_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, SELECTED, SELECT_ROWS_DEFINITION, UNCERTAIN, UPDATED, UPDATE_ROW_DEFINITION, UPSERTED, UPSERT_ROWS_DEFINITION

def upsert_rows_upserted(value: UpsertRowsOutput, failure: Failure | None = None) -> Case[UpsertRowsOutput]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_rows_upserted, '__module__', "dex_connectors.supabase.supabasemock")

def upsert_rows_provider_rejected(value: UpsertRowsOutput, failure: Failure | None = None) -> Case[UpsertRowsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_rows_provider_rejected, '__module__', "dex_connectors.supabase.supabasemock")

def upsert_rows_invalid_response(value: UpsertRowsOutput, failure: Failure | None = None) -> Case[UpsertRowsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_rows_invalid_response, '__module__', "dex_connectors.supabase.supabasemock")

def upsert_rows_defect(value: UpsertRowsOutput, failure: Failure | None = None) -> Case[UpsertRowsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_rows_defect, '__module__', "dex_connectors.supabase.supabasemock")

def upsert_rows_retry(failure: Failure, after_seconds: float = 0) -> Case[UpsertRowsOutput]:
    return Case.retry(failure, after_seconds)

setattr(upsert_rows_retry, '__module__', "dex_connectors.supabase.supabasemock")

def upsert_rows_default_upsert_rows() -> Case[UpsertRowsOutput]:
    return Case.branch_result(UPSERTED, UpsertRowsOutput(data=[{'id': 1, 'name': 'Meridian'}]))

setattr(upsert_rows_default_upsert_rows, '__module__', "dex_connectors.supabase.supabasemock")

def select_rows_selected(value: SelectRowsOutput, failure: Failure | None = None) -> Case[SelectRowsOutput]:
    return Case.branch_result(SELECTED, value, failure)

setattr(select_rows_selected, '__module__', "dex_connectors.supabase.supabasemock")

def select_rows_provider_rejected(value: SelectRowsOutput, failure: Failure | None = None) -> Case[SelectRowsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(select_rows_provider_rejected, '__module__', "dex_connectors.supabase.supabasemock")

def select_rows_invalid_response(value: SelectRowsOutput, failure: Failure | None = None) -> Case[SelectRowsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(select_rows_invalid_response, '__module__', "dex_connectors.supabase.supabasemock")

def select_rows_defect(value: SelectRowsOutput, failure: Failure | None = None) -> Case[SelectRowsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(select_rows_defect, '__module__', "dex_connectors.supabase.supabasemock")

def select_rows_retry(failure: Failure, after_seconds: float = 0) -> Case[SelectRowsOutput]:
    return Case.retry(failure, after_seconds)

setattr(select_rows_retry, '__module__', "dex_connectors.supabase.supabasemock")

def select_rows_default_select_rows() -> Case[SelectRowsOutput]:
    return Case.branch_result(SELECTED, SelectRowsOutput(data=[{'id': 1, 'name': 'Meridian'}]))

setattr(select_rows_default_select_rows, '__module__', "dex_connectors.supabase.supabasemock")

def get_row_found(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_row_found, '__module__', "dex_connectors.supabase.supabasemock")

def get_row_not_found(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_row_not_found, '__module__', "dex_connectors.supabase.supabasemock")

def get_row_provider_rejected(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_row_provider_rejected, '__module__', "dex_connectors.supabase.supabasemock")

def get_row_invalid_response(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_row_invalid_response, '__module__', "dex_connectors.supabase.supabasemock")

def get_row_defect(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_row_defect, '__module__', "dex_connectors.supabase.supabasemock")

def get_row_retry(failure: Failure, after_seconds: float = 0) -> Case[GetRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_row_retry, '__module__', "dex_connectors.supabase.supabasemock")

def get_row_default_get_row() -> Case[GetRowOutput]:
    return Case.branch_result(FOUND, GetRowOutput(data={'id': 1, 'name': 'Meridian'}))

setattr(get_row_default_get_row, '__module__', "dex_connectors.supabase.supabasemock")

def update_row_updated(value: UpdateRowOutput, failure: Failure | None = None) -> Case[UpdateRowOutput]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_row_updated, '__module__', "dex_connectors.supabase.supabasemock")

def update_row_provider_rejected(value: UpdateRowOutput, failure: Failure | None = None) -> Case[UpdateRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_row_provider_rejected, '__module__', "dex_connectors.supabase.supabasemock")

def update_row_invalid_response(value: UpdateRowOutput, failure: Failure | None = None) -> Case[UpdateRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_row_invalid_response, '__module__', "dex_connectors.supabase.supabasemock")

def update_row_defect(value: UpdateRowOutput, failure: Failure | None = None) -> Case[UpdateRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_row_defect, '__module__', "dex_connectors.supabase.supabasemock")

def update_row_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdateRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(update_row_retry, '__module__', "dex_connectors.supabase.supabasemock")

def update_row_default_update_row() -> Case[UpdateRowOutput]:
    return Case.branch_result(UPDATED, UpdateRowOutput(data=[{'id': 1, 'name': 'Meridian'}]))

setattr(update_row_default_update_row, '__module__', "dex_connectors.supabase.supabasemock")

def delete_row_deleted(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_row_deleted, '__module__', "dex_connectors.supabase.supabasemock")

def delete_row_provider_rejected(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_row_provider_rejected, '__module__', "dex_connectors.supabase.supabasemock")

def delete_row_invalid_response(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_row_invalid_response, '__module__', "dex_connectors.supabase.supabasemock")

def delete_row_defect(value: DeleteRowOutput, failure: Failure | None = None) -> Case[DeleteRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_row_defect, '__module__', "dex_connectors.supabase.supabasemock")

def delete_row_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_row_retry, '__module__', "dex_connectors.supabase.supabasemock")

def delete_row_default_delete_row() -> Case[DeleteRowOutput]:
    return Case.branch_result(DELETED, DeleteRowOutput(data=[{'id': 1, 'name': 'Meridian'}]))

setattr(delete_row_default_delete_row, '__module__', "dex_connectors.supabase.supabasemock")

def create_row_created(value: CreateRowOutput, failure: Failure | None = None) -> Case[CreateRowOutput]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_row_created, '__module__', "dex_connectors.supabase.supabasemock")

def create_row_provider_rejected(value: CreateRowOutput, failure: Failure | None = None) -> Case[CreateRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_row_provider_rejected, '__module__', "dex_connectors.supabase.supabasemock")

def create_row_defect(value: CreateRowOutput, failure: Failure | None = None) -> Case[CreateRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_row_defect, '__module__', "dex_connectors.supabase.supabasemock")

def create_row_uncertain(value: CreateRowOutput, failure: Failure) -> Case[CreateRowOutput]:
    return Case.uncertain(value, failure)

setattr(create_row_uncertain, '__module__', "dex_connectors.supabase.supabasemock")

def create_row_retry(failure: Failure, after_seconds: float = 0) -> Case[CreateRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(create_row_retry, '__module__', "dex_connectors.supabase.supabasemock")

def create_row_default_create_row() -> Case[CreateRowOutput]:
    return Case.branch_result(CREATED, CreateRowOutput(data={'id': 1, 'external_key': 'meridian', 'name': 'Meridian'}))

setattr(create_row_default_create_row, '__module__', "dex_connectors.supabase.supabasemock")


class Mock:

    def __init__(self, connection_name: str = "supabase") -> None:
        self.upsert_rows_script: Mutation[UpsertRowsInput, UpsertRowsOutput] = Mutation(UPSERT_ROWS_DEFINITION)
        self.upsert_rows_script.default(upsert_rows_default_upsert_rows())
        self.select_rows_script: Query[SelectRowsInput, SelectRowsOutput] = Query(SELECT_ROWS_DEFINITION)
        self.select_rows_script.default(select_rows_default_select_rows())
        self.get_row_script: Query[GetRowInput, GetRowOutput] = Query(GET_ROW_DEFINITION)
        self.get_row_script.default(get_row_default_get_row())
        self.update_row_script: Mutation[UpdateRowInput, UpdateRowOutput] = Mutation(UPDATE_ROW_DEFINITION)
        self.update_row_script.default(update_row_default_update_row())
        self.delete_row_script: Mutation[DeleteRowInput, DeleteRowOutput] = Mutation(DELETE_ROW_DEFINITION)
        self.delete_row_script.default(delete_row_default_delete_row())
        self.create_row_script: Mutation[CreateRowInput, CreateRowOutput] = Mutation(CREATE_ROW_DEFINITION)
        self.create_row_script.default(create_row_default_create_row())
        self._connection = new_connection_with_operations(
            upsert_rows=self.upsert_rows_script,
            select_rows=self.select_rows_script,
            get_row=self.get_row_script,
            update_row=self.update_row_script,
            delete_row=self.delete_row_script,
            create_row=self.create_row_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.supabase.supabasemock")

__all__ = [
    "Mock",
    "upsert_rows_upserted",
    "upsert_rows_provider_rejected",
    "upsert_rows_invalid_response",
    "upsert_rows_defect",
    "upsert_rows_retry",
    "upsert_rows_default_upsert_rows",
    "select_rows_selected",
    "select_rows_provider_rejected",
    "select_rows_invalid_response",
    "select_rows_defect",
    "select_rows_retry",
    "select_rows_default_select_rows",
    "get_row_found",
    "get_row_not_found",
    "get_row_provider_rejected",
    "get_row_invalid_response",
    "get_row_defect",
    "get_row_retry",
    "get_row_default_get_row",
    "update_row_updated",
    "update_row_provider_rejected",
    "update_row_invalid_response",
    "update_row_defect",
    "update_row_retry",
    "update_row_default_update_row",
    "delete_row_deleted",
    "delete_row_provider_rejected",
    "delete_row_invalid_response",
    "delete_row_defect",
    "delete_row_retry",
    "delete_row_default_delete_row",
    "create_row_created",
    "create_row_provider_rejected",
    "create_row_defect",
    "create_row_uncertain",
    "create_row_retry",
    "create_row_default_create_row",
]
