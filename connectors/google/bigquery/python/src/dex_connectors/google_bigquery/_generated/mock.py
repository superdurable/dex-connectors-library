# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import BigQueryCell, BigQueryRow, Dataset, DatasetsPage, GetDatasetInput, GetQueryResultsInput, GetTableInput, ListDatasetsInput, ListTableRowsInput, ListTablesInput, QueryResultsPage, RunReadQueryInput, Table, TableField, TableRowsPage, TablesPage
from .definitions import CONNECTOR_ID, COMPLETED, DEFECT, FOUND, GET_DATASET_DEFINITION, GET_QUERY_RESULTS_DEFINITION, GET_TABLE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DATASETS_DEFINITION, LIST_TABLES_DEFINITION, LIST_TABLE_ROWS_DEFINITION, NOT_FOUND, PENDING, PROVIDER_REJECTED, RUN_READ_QUERY_DEFINITION

def get_dataset_found(value: Dataset, failure: Failure | None = None) -> Case[Dataset]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_dataset_found, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_dataset_not_found(value: Dataset, failure: Failure | None = None) -> Case[Dataset]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_dataset_not_found, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_dataset_provider_rejected(value: Dataset, failure: Failure | None = None) -> Case[Dataset]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_dataset_provider_rejected, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_dataset_invalid_response(value: Dataset, failure: Failure | None = None) -> Case[Dataset]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_dataset_invalid_response, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_dataset_defect(value: Dataset, failure: Failure | None = None) -> Case[Dataset]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_dataset_defect, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_dataset_retry(failure: Failure, after_seconds: float = 0) -> Case[Dataset]:
    return Case.retry(failure, after_seconds)

setattr(get_dataset_retry, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_dataset_found_default() -> Case[Dataset]:
    return Case.branch_result(FOUND, Dataset(id='reporting', project_id='sample-project', friendly_name='Reporting'))

setattr(get_dataset_found_default, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_tables_listed(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tables_listed, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_tables_not_found(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_tables_not_found, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_tables_provider_rejected(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tables_provider_rejected, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_tables_invalid_response(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tables_invalid_response, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_tables_defect(value: TablesPage, failure: Failure | None = None) -> Case[TablesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tables_defect, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_tables_retry(failure: Failure, after_seconds: float = 0) -> Case[TablesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tables_retry, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_tables_listed_default() -> Case[TablesPage]:
    return Case.branch_result(LISTED, TablesPage(tables=(Table(id='daily', dataset_id='reporting', project_id='sample-project', type='TABLE'),)))

setattr(list_tables_listed_default, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_table_found(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_table_found, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_table_not_found(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_table_not_found, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_table_provider_rejected(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_table_provider_rejected, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_table_invalid_response(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_table_invalid_response, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_table_defect(value: Table, failure: Failure | None = None) -> Case[Table]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_table_defect, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_table_retry(failure: Failure, after_seconds: float = 0) -> Case[Table]:
    return Case.retry(failure, after_seconds)

setattr(get_table_retry, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_table_found_default() -> Case[Table]:
    return Case.branch_result(FOUND, Table(id='daily', dataset_id='reporting', project_id='sample-project', type='TABLE', fields=(TableField(name='country', type='STRING'),)))

setattr(get_table_found_default, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_table_rows_listed(value: TableRowsPage, failure: Failure | None = None) -> Case[TableRowsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_table_rows_listed, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_table_rows_not_found(value: TableRowsPage, failure: Failure | None = None) -> Case[TableRowsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_table_rows_not_found, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_table_rows_provider_rejected(value: TableRowsPage, failure: Failure | None = None) -> Case[TableRowsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_table_rows_provider_rejected, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_table_rows_invalid_response(value: TableRowsPage, failure: Failure | None = None) -> Case[TableRowsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_table_rows_invalid_response, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_table_rows_defect(value: TableRowsPage, failure: Failure | None = None) -> Case[TableRowsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_table_rows_defect, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_table_rows_retry(failure: Failure, after_seconds: float = 0) -> Case[TableRowsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_table_rows_retry, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_table_rows_listed_default() -> Case[TableRowsPage]:
    return Case.branch_result(LISTED, TableRowsPage(rows=(BigQueryRow(cells=(BigQueryCell(value='US'),)),)))

setattr(list_table_rows_listed_default, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def run_read_query_completed(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(COMPLETED, value, failure)

setattr(run_read_query_completed, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def run_read_query_pending(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(PENDING, value, failure)

setattr(run_read_query_pending, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def run_read_query_provider_rejected(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(run_read_query_provider_rejected, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def run_read_query_invalid_response(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(run_read_query_invalid_response, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def run_read_query_defect(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(run_read_query_defect, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def run_read_query_retry(failure: Failure, after_seconds: float = 0) -> Case[QueryResultsPage]:
    return Case.retry(failure, after_seconds)

setattr(run_read_query_retry, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def run_read_query_completed_default() -> Case[QueryResultsPage]:
    return Case.branch_result(COMPLETED, QueryResultsPage(job_id='sample-job', rows=(BigQueryRow(cells=(BigQueryCell(value='US'),)),)))

setattr(run_read_query_completed_default, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_completed(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(COMPLETED, value, failure)

setattr(get_query_results_completed, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_pending(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(PENDING, value, failure)

setattr(get_query_results_pending, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_not_found(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_query_results_not_found, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_provider_rejected(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_query_results_provider_rejected, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_invalid_response(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_query_results_invalid_response, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_defect(value: QueryResultsPage, failure: Failure | None = None) -> Case[QueryResultsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_query_results_defect, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_retry(failure: Failure, after_seconds: float = 0) -> Case[QueryResultsPage]:
    return Case.retry(failure, after_seconds)

setattr(get_query_results_retry, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def get_query_results_completed_default() -> Case[QueryResultsPage]:
    return Case.branch_result(COMPLETED, QueryResultsPage(job_id='sample-job', rows=(BigQueryRow(cells=(BigQueryCell(value='US'),)),)))

setattr(get_query_results_completed_default, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_datasets_listed(value: DatasetsPage, failure: Failure | None = None) -> Case[DatasetsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_datasets_listed, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_datasets_provider_rejected(value: DatasetsPage, failure: Failure | None = None) -> Case[DatasetsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_datasets_provider_rejected, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_datasets_invalid_response(value: DatasetsPage, failure: Failure | None = None) -> Case[DatasetsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_datasets_invalid_response, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_datasets_defect(value: DatasetsPage, failure: Failure | None = None) -> Case[DatasetsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_datasets_defect, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_datasets_retry(failure: Failure, after_seconds: float = 0) -> Case[DatasetsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_datasets_retry, '__module__', "dex_connectors.google_bigquery.bigquerymock")

def list_datasets_listed_default() -> Case[DatasetsPage]:
    return Case.branch_result(LISTED, DatasetsPage(datasets=(Dataset(id='sample_dataset', project_id='sample-project', friendly_name='Sample Dataset'),), next_page_token=''))

setattr(list_datasets_listed_default, '__module__', "dex_connectors.google_bigquery.bigquerymock")


class Mock:

    def __init__(self, connection_name: str = "google-bigquery") -> None:
        self.get_dataset_script: Query[GetDatasetInput, Dataset] = Query(GET_DATASET_DEFINITION)
        self.get_dataset_script.default(get_dataset_found_default())
        self.list_tables_script: Query[ListTablesInput, TablesPage] = Query(LIST_TABLES_DEFINITION)
        self.list_tables_script.default(list_tables_listed_default())
        self.get_table_script: Query[GetTableInput, Table] = Query(GET_TABLE_DEFINITION)
        self.get_table_script.default(get_table_found_default())
        self.list_table_rows_script: Query[ListTableRowsInput, TableRowsPage] = Query(LIST_TABLE_ROWS_DEFINITION)
        self.list_table_rows_script.default(list_table_rows_listed_default())
        self.run_read_query_script: Query[RunReadQueryInput, QueryResultsPage] = Query(RUN_READ_QUERY_DEFINITION)
        self.run_read_query_script.default(run_read_query_completed_default())
        self.get_query_results_script: Query[GetQueryResultsInput, QueryResultsPage] = Query(GET_QUERY_RESULTS_DEFINITION)
        self.get_query_results_script.default(get_query_results_completed_default())
        self.list_datasets_script: Query[ListDatasetsInput, DatasetsPage] = Query(LIST_DATASETS_DEFINITION)
        self.list_datasets_script.default(list_datasets_listed_default())
        self._connection = new_connection_with_operations(
            get_dataset=self.get_dataset_script,
            list_tables=self.list_tables_script,
            get_table=self.get_table_script,
            list_table_rows=self.list_table_rows_script,
            run_read_query=self.run_read_query_script,
            get_query_results=self.get_query_results_script,
            list_datasets=self.list_datasets_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_bigquery.bigquerymock")

__all__ = [
    "Mock",
    "get_dataset_found",
    "get_dataset_not_found",
    "get_dataset_provider_rejected",
    "get_dataset_invalid_response",
    "get_dataset_defect",
    "get_dataset_retry",
    "get_dataset_found_default",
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
    "list_table_rows_listed",
    "list_table_rows_not_found",
    "list_table_rows_provider_rejected",
    "list_table_rows_invalid_response",
    "list_table_rows_defect",
    "list_table_rows_retry",
    "list_table_rows_listed_default",
    "run_read_query_completed",
    "run_read_query_pending",
    "run_read_query_provider_rejected",
    "run_read_query_invalid_response",
    "run_read_query_defect",
    "run_read_query_retry",
    "run_read_query_completed_default",
    "get_query_results_completed",
    "get_query_results_pending",
    "get_query_results_not_found",
    "get_query_results_provider_rejected",
    "get_query_results_invalid_response",
    "get_query_results_defect",
    "get_query_results_retry",
    "get_query_results_completed_default",
    "list_datasets_listed",
    "list_datasets_provider_rejected",
    "list_datasets_invalid_response",
    "list_datasets_defect",
    "list_datasets_retry",
    "list_datasets_listed_default",
]
