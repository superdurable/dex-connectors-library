# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public manifest-backed mock helpers."""

from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk.connectormock import Case as Case
from dex_connectors.sdk.connectormock import Query as Query

from .._generated.mock import Mock as Mock
from .._generated.mock import (
    get_doc_defect,
    get_doc_found,
    get_doc_found_default,
    get_doc_invalid_response,
    get_doc_not_found,
    get_doc_provider_rejected,
    get_doc_retry,
    get_row_defect,
    get_row_found,
    get_row_invalid_response,
    get_row_not_found,
    get_row_provider_rejected,
    get_row_retry,
    get_table_defect,
    get_table_found,
    get_table_found_default,
    get_table_invalid_response,
    get_table_not_found,
    get_table_provider_rejected,
    get_table_retry,
    list_columns_defect,
    list_columns_invalid_response,
    list_columns_listed,
    list_columns_listed_default,
    list_columns_not_found,
    list_columns_provider_rejected,
    list_columns_retry,
    list_docs_defect,
    list_docs_invalid_response,
    list_docs_listed,
    list_docs_listed_default,
    list_docs_provider_rejected,
    list_docs_retry,
    list_rows_defect,
    list_rows_invalid_response,
    list_rows_listed,
    list_rows_provider_rejected,
    list_rows_retry,
    list_tables_defect,
    list_tables_invalid_response,
    list_tables_listed,
    list_tables_listed_default,
    list_tables_not_found,
    list_tables_provider_rejected,
    list_tables_retry,
)
from .._generated.mock import get_row_default_get_row as get_row_default_get_row
from .._generated.mock import list_rows_default_list_rows as list_rows_default_list_rows
from ..client import CONNECTOR_ID as CONNECTOR_ID
from ..client import GET_ROW_DEFINITION as GET_ROW_DEFINITION
from ..client import LIST_ROWS_DEFINITION as LIST_ROWS_DEFINITION
from ..connection import Connection as Connection
from ..connection import new_connection_with_operations as new_connection_with_operations
from ..models import GetRowInput as GetRowInput
from ..models import GetRowOutput as GetRowOutput
from ..models import ListRowsInput as ListRowsInput
from ..models import ListRowsOutput as ListRowsOutput

__all__ = [
    "list_rows_listed",
    "list_rows_provider_rejected",
    "list_rows_invalid_response",
    "list_rows_defect",
    "list_rows_retry",
    "get_row_found",
    "get_row_not_found",
    "get_row_provider_rejected",
    "get_row_invalid_response",
    "get_row_defect",
    "get_row_retry",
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
    "Mock",
    "list_rows_default_list_rows",
    "get_row_default_get_row",
]

Mock.__doc__ = "Script Coda Queries, defaulting to their manifest answers."

list_rows_default_list_rows.__doc__ = "Return the manifest's listRows defaultListRows answer."
get_row_default_get_row.__doc__ = "Return the manifest's getRow defaultGetRow answer."
