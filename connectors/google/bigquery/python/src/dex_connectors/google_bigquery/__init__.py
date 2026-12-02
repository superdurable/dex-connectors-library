# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""BigQuery operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    BigQueryCell,
    BigQueryRow,
    Dataset,
    DatasetsPage,
    GetDatasetInput,
    GetQueryResultsInput,
    GetTableInput,
    ListDatasetsInput,
    ListTableRowsInput,
    ListTablesInput,
    QueryResultsPage,
    RunReadQueryInput,
    Table,
    TableField,
    TableRowsPage,
    TablesPage,
)
from .operations import ListDatasetsOperation
from .reads import (
    GetDatasetOperation,
    GetQueryResultsOperation,
    GetTableOperation,
    ListTableRowsOperation,
    ListTablesOperation,
    RunReadQueryOperation,
)
from .steps import (
    new_get_dataset_step,
    new_get_query_results_step,
    new_get_table_step,
    new_list_datasets_step,
    new_list_table_rows_step,
    new_list_tables_step,
    new_run_read_query_step,
)

__all__ = [
    "BigQueryCell",
    "BigQueryRow",
    "GetDatasetInput",
    "GetQueryResultsInput",
    "GetTableInput",
    "ListTableRowsInput",
    "ListTablesInput",
    "QueryResultsPage",
    "RunReadQueryInput",
    "Table",
    "TableField",
    "TableRowsPage",
    "TablesPage",
    "GetDatasetOperation",
    "ListTablesOperation",
    "GetTableOperation",
    "ListTableRowsOperation",
    "RunReadQueryOperation",
    "GetQueryResultsOperation",
    "new_get_dataset_step",
    "new_list_tables_step",
    "new_get_table_step",
    "new_list_table_rows_step",
    "new_run_read_query_step",
    "new_get_query_results_step",
    "Dataset",
    "DatasetsPage",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "ListDatasetsInput",
    "ListDatasetsOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_list_datasets_step",
    "new_project_connection",
]
