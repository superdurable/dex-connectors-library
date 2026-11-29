# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Column, ColumnsPage, Doc, DocsPage, GetDocInput, GetRowInput, GetRowOutput, GetTableInput, ListColumnsInput, ListDocsInput, ListRowsInput, ListRowsOutput, ListTablesInput, Table, TablesPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_DOC_DEFINITION, GET_ROW_DEFINITION, GET_TABLE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COLUMNS_DEFINITION, LIST_DOCS_DEFINITION, LIST_ROWS_DEFINITION, LIST_TABLES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_rows_listed(value: ListRowsOutput, failure: Failure | None = None) -> Case[ListRowsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_rows_listed, '__module__', "dex_connectors.coda.codamock")

def list_rows_provider_rejected(value: ListRowsOutput, failure: Failure | None = None) -> Case[ListRowsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_rows_provider_rejected, '__module__', "dex_connectors.coda.codamock")

def list_rows_invalid_response(value: ListRowsOutput, failure: Failure | None = None) -> Case[ListRowsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_rows_invalid_response, '__module__', "dex_connectors.coda.codamock")

def list_rows_defect(value: ListRowsOutput, failure: Failure | None = None) -> Case[ListRowsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_rows_defect, '__module__', "dex_connectors.coda.codamock")

def list_rows_retry(failure: Failure, after_seconds: float = 0) -> Case[ListRowsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_rows_retry, '__module__', "dex_connectors.coda.codamock")

def list_rows_default_list_rows() -> Case[ListRowsOutput]:
    return Case.branch_result(LISTED, ListRowsOutput(data={'items': [{'id': 'i-Meridian', 'name': 'Meridian', 'values': {'c-Name': 'Meridian'}}], 'nextPageToken': ''}))

setattr(list_rows_default_list_rows, '__module__', "dex_connectors.coda.codamock")

def get_row_found(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_row_found, '__module__', "dex_connectors.coda.codamock")

def get_row_not_found(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_row_not_found, '__module__', "dex_connectors.coda.codamock")

def get_row_provider_rejected(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_row_provider_rejected, '__module__', "dex_connectors.coda.codamock")

def get_row_invalid_response(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_row_invalid_response, '__module__', "dex_connectors.coda.codamock")

def get_row_defect(value: GetRowOutput, failure: Failure | None = None) -> Case[GetRowOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_row_defect, '__module__', "dex_connectors.coda.codamock")

def get_row_retry(failure: Failure, after_seconds: float = 0) -> Case[GetRowOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_row_retry, '__module__', "dex_connectors.coda.codamock")

def get_row_default_get_row() -> Case[GetRowOutput]:
    return Case.branch_result(FOUND, GetRowOutput(data={'id': 'i-Meridian', 'name': 'Meridian', 'values': {'c-Name': 'Meridian'}}))

setattr(get_row_default_get_row, '__module__', "dex_connectors.coda.codamock")

def list_docs_listed(value: DocsPage, failure: Failure | None = None) -> Case[DocsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_docs_listed, '__module__', "dex_connectors.coda.codamock")

def list_docs_provider_rejected(value: DocsPage, failure: Failure | None = None) -> Case[DocsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_docs_provider_rejected, '__module__', "dex_connectors.coda.codamock")

def list_docs_invalid_response(value: DocsPage, failure: Failure | None = None) -> Case[DocsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_docs_invalid_response, '__module__', "dex_connectors.coda.codamock")

def list_docs_defect(value: DocsPage, failure: Failure | None = None) -> Case[DocsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_docs_defect, '__module__', "dex_connectors.coda.codamock")

def list_docs_retry(failure: Failure, after_seconds: float = 0) -> Case[DocsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_docs_retry, '__module__', "dex_connectors.coda.codamock")

def list_docs_listed_default() -> Case[DocsPage]:
    return Case.branch_result(LISTED, DocsPage(items=(Doc(id='AbCDeFGH', name='Meridian'),), next_page_token=''))

setattr(list_docs_listed_default, '__module__', "dex_connectors.coda.codamock")

def get_doc_found(value: Doc, failure: Failure | None = None) -> Case[Doc]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_doc_found, '__module__', "dex_connectors.coda.codamock")

def get_doc_not_found(value: Doc, failure: Failure | None = None) -> Case[Doc]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_doc_not_found, '__module__', "dex_connectors.coda.codamock")

def get_doc_provider_rejected(value: Doc, failure: Failure | None = None) -> Case[Doc]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_doc_provider_rejected, '__module__', "dex_connectors.coda.codamock")

def get_doc_invalid_response(value: Doc, failure: Failure | None = None) -> Case[Doc]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_doc_invalid_response, '__module__', "dex_connectors.coda.codamock")

def get_doc_defect(value: Doc, failure: Failure | None = None) -> Case[Doc]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_doc_defect, '__module__', "dex_connectors.coda.codamock")

def get_doc_retry(failure: Failure, after_seconds: float = 0) -> Case[Doc]:
    return Case.retry(failure, after_seconds)

setattr(get_doc_retry, '__module__', "dex_connectors.coda.codamock")

def get_doc_found_default() -> Case[Doc]:
    return Case.branch_result(FOUND, Doc(id='AbCDeFGH', name='Meridian'))

setattr(get_doc_found_default, '__module__', "dex_connectors.coda.codamock")

def list_tables_listed(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tables_listed, '__module__', "dex_connectors.coda.codamock")

def list_tables_not_found(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_tables_not_found, '__module__', "dex_connectors.coda.codamock")

def list_tables_provider_rejected(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tables_provider_rejected, '__module__', "dex_connectors.coda.codamock")

def list_tables_invalid_response(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tables_invalid_response, '__module__', "dex_connectors.coda.codamock")

def list_tables_defect(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tables_defect, '__module__', "dex_connectors.coda.codamock")

def list_tables_retry(failure: Failure, after_seconds: float = 0) -> Case[TablesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tables_retry, '__module__', "dex_connectors.coda.codamock")

def list_tables_listed_default() -> Case[TablesPage]:
    return Case.branch_result(LISTED, TablesPage(items=(Table(id='grid-pqRst-U', name='Accounts'),), next_page_token=''))

setattr(list_tables_listed_default, '__module__', "dex_connectors.coda.codamock")

def get_table_found(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_table_found, '__module__', "dex_connectors.coda.codamock")

def get_table_not_found(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_table_not_found, '__module__', "dex_connectors.coda.codamock")

def get_table_provider_rejected(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_table_provider_rejected, '__module__', "dex_connectors.coda.codamock")

def get_table_invalid_response(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_table_invalid_response, '__module__', "dex_connectors.coda.codamock")

def get_table_defect(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_table_defect, '__module__', "dex_connectors.coda.codamock")

def get_table_retry(failure: Failure, after_seconds: float = 0) -> Case[Table]:
    return Case.retry(failure, after_seconds)

setattr(get_table_retry, '__module__', "dex_connectors.coda.codamock")

def get_table_found_default() -> Case[Table]:
    return Case.branch_result(FOUND, Table(id='grid-pqRst-U', name='Accounts'))

setattr(get_table_found_default, '__module__', "dex_connectors.coda.codamock")

def list_columns_listed(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_columns_listed, '__module__', "dex_connectors.coda.codamock")

def list_columns_not_found(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_columns_not_found, '__module__', "dex_connectors.coda.codamock")

def list_columns_provider_rejected(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_columns_provider_rejected, '__module__', "dex_connectors.coda.codamock")

def list_columns_invalid_response(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_columns_invalid_response, '__module__', "dex_connectors.coda.codamock")

def list_columns_defect(value: ColumnsPage, failure: Failure | None = None) -> Case[ColumnsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_columns_defect, '__module__', "dex_connectors.coda.codamock")

def list_columns_retry(failure: Failure, after_seconds: float = 0) -> Case[ColumnsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_columns_retry, '__module__', "dex_connectors.coda.codamock")

def list_columns_listed_default() -> Case[ColumnsPage]:
    return Case.branch_result(LISTED, ColumnsPage(items=(Column(id='c-Name', name='Name'),), next_page_token=''))

setattr(list_columns_listed_default, '__module__', "dex_connectors.coda.codamock")


class Mock:

    def __init__(self, connection_name: str = "coda") -> None:
        self.list_rows_script: Query[ListRowsInput, ListRowsOutput] = Query(LIST_ROWS_DEFINITION)
        self.list_rows_script.default(list_rows_default_list_rows())
        self.get_row_script: Query[GetRowInput, GetRowOutput] = Query(GET_ROW_DEFINITION)
        self.get_row_script.default(get_row_default_get_row())
        self.list_docs_script: Query[ListDocsInput, DocsPage] = Query(LIST_DOCS_DEFINITION)
        self.list_docs_script.default(list_docs_listed_default())
        self.get_doc_script: Query[GetDocInput, Doc] = Query(GET_DOC_DEFINITION)
        self.get_doc_script.default(get_doc_found_default())
        self.list_tables_script: Query[ListTablesInput, TablesPage] = Query(LIST_TABLES_DEFINITION)
        self.list_tables_script.default(list_tables_listed_default())
        self.get_table_script: Query[GetTableInput, Table] = Query(GET_TABLE_DEFINITION)
        self.get_table_script.default(get_table_found_default())
        self.list_columns_script: Query[ListColumnsInput, ColumnsPage] = Query(LIST_COLUMNS_DEFINITION)
        self.list_columns_script.default(list_columns_listed_default())
        self._connection = new_connection_with_operations(
            list_rows=self.list_rows_script,
            get_row=self.get_row_script,
            list_docs=self.list_docs_script,
            get_doc=self.get_doc_script,
            list_tables=self.list_tables_script,
            get_table=self.get_table_script,
            list_columns=self.list_columns_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.coda.codamock")

__all__ = [
    "Mock",
    "list_rows_listed",
    "list_rows_provider_rejected",
    "list_rows_invalid_response",
    "list_rows_defect",
    "list_rows_retry",
    "list_rows_default_list_rows",
    "get_row_found",
    "get_row_not_found",
    "get_row_provider_rejected",
    "get_row_invalid_response",
    "get_row_defect",
    "get_row_retry",
    "get_row_default_get_row",
    "list_docs_listed",
    "list_docs_provider_rejected",
    "list_docs_invalid_response",
    "list_docs_defect",
    "list_docs_retry",
    "list_docs_listed_default",
    "get_doc_found",
    "get_doc_not_found",
    "get_doc_provider_rejected",
    "get_doc_invalid_response",
    "get_doc_defect",
    "get_doc_retry",
    "get_doc_found_default",
    "list_tables_listed",
    "list_tables_not_found",
    "list_tables_provider_rejected",
    "list_tables_invalid_response",
    "list_tables_defect",
    "list_tables_retry",
    "list_tables_listed_default",
    "get_table_found",
    "get_table_not_found",
    "get_table_provider_rejected",
    "get_table_invalid_response",
    "get_table_defect",
    "get_table_retry",
    "get_table_found_default",
    "list_columns_listed",
    "list_columns_not_found",
    "list_columns_provider_rejected",
    "list_columns_invalid_response",
    "list_columns_defect",
    "list_columns_retry",
    "list_columns_listed_default",
]
