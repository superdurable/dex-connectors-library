# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable BigQuery metadata and row Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.google_bigquery import (
    Connection,
    Dataset,
    GetDatasetInput,
    GetQueryResultsInput,
    GetTableInput,
    ListTableRowsInput,
    ListTablesInput,
    QueryResultsPage,
    RunReadQueryInput,
    Table,
    TableRowsPage,
    TablesPage,
    new_get_dataset_step,
    new_get_query_results_step,
    new_get_table_step,
    new_list_table_rows_step,
    new_list_tables_step,
    new_run_read_query_step,
)

CONNECTION_NAME = "google-bigquery"


# dex:group group-id:google-bigquery group-label:"BigQuery"
# dex:explanation text:"Return the found result."
class _GetDatasetCompleted(dex.Step[QueryResult[Dataset]]):
    def get_step_type(self) -> str:
        return "BigQueryGetDatasetCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Dataset]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDatasetFlow(dex.Flow[GetDatasetInput]):
    """Read one dataset by project and dataset ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetDatasetCompleted()
        self._operation = new_get_dataset_step(
            step_type="BigQueryGetDataset",
            step_input_type=GetDatasetInput,
            annotations={
                "groupId": "google-bigquery",
                "groupLabel": "BigQuery",
                "explanation": "Read one dataset by project and dataset ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BigQueryGetDatasetPython"

    def get_steps(self) -> dex.StepList[GetDatasetInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-bigquery group-label:"BigQuery"
# dex:explanation text:"Return the listed result."
class _ListTablesCompleted(dex.Step[QueryResult[TablesPage]]):
    def get_step_type(self) -> str:
        return "BigQueryListTablesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TablesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTablesFlow(dex.Flow[ListTablesInput]):
    """Read one page of table identities from a dataset."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTablesCompleted()
        self._operation = new_list_tables_step(
            step_type="BigQueryListTables",
            step_input_type=ListTablesInput,
            annotations={
                "groupId": "google-bigquery",
                "groupLabel": "BigQuery",
                "explanation": "Read one page of table identities from a dataset.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BigQueryListTablesPython"

    def get_steps(self) -> dex.StepList[ListTablesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-bigquery group-label:"BigQuery"
# dex:explanation text:"Return the found result."
class _GetTableCompleted(dex.Step[QueryResult[Table]]):
    def get_step_type(self) -> str:
        return "BigQueryGetTableCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Table]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTableFlow(dex.Flow[GetTableInput]):
    """Read one table and its top-level schema."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTableCompleted()
        self._operation = new_get_table_step(
            step_type="BigQueryGetTable",
            step_input_type=GetTableInput,
            annotations={
                "groupId": "google-bigquery",
                "groupLabel": "BigQuery",
                "explanation": "Read one table and its top-level schema.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BigQueryGetTablePython"

    def get_steps(self) -> dex.StepList[GetTableInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-bigquery group-label:"BigQuery"
# dex:explanation text:"Return the listed result."
class _ListTableRowsCompleted(dex.Step[QueryResult[TableRowsPage]]):
    def get_step_type(self) -> str:
        return "BigQueryListTableRowsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TableRowsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTableRowsFlow(dex.Flow[ListTableRowsInput]):
    """Read one bounded page of table rows."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTableRowsCompleted()
        self._operation = new_list_table_rows_step(
            step_type="BigQueryListTableRows",
            step_input_type=ListTableRowsInput,
            annotations={
                "groupId": "google-bigquery",
                "groupLabel": "BigQuery",
                "explanation": "Read one bounded page of table rows.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BigQueryListTableRowsPython"

    def get_steps(self) -> dex.StepList[ListTableRowsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-bigquery group-label:"BigQuery"
# dex:explanation text:"Return the completed result."
class _RunReadQueryCompleted(dex.Step[QueryResult[QueryResultsPage]]):
    def get_step_type(self) -> str:
        return "BigQueryRunReadQueryCompleted"

    def execute(self, context: dex.Context, input: QueryResult[QueryResultsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RunReadQueryFlow(dex.Flow[RunReadQueryInput]):
    """Submit one SELECT statement with a billing ceiling."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RunReadQueryCompleted()
        self._operation = new_run_read_query_step(
            step_type="BigQueryRunReadQuery",
            step_input_type=RunReadQueryInput,
            annotations={
                "groupId": "google-bigquery",
                "groupLabel": "BigQuery",
                "explanation": "Submit one SELECT statement with a billing ceiling.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            completed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BigQueryRunReadQueryPython"

    def get_steps(self) -> dex.StepList[RunReadQueryInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-bigquery group-label:"BigQuery"
# dex:explanation text:"Return the completed result."
class _GetQueryResultsCompleted(dex.Step[QueryResult[QueryResultsPage]]):
    def get_step_type(self) -> str:
        return "BigQueryGetQueryResultsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[QueryResultsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetQueryResultsFlow(dex.Flow[GetQueryResultsInput]):
    """Read one result page for a query job."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetQueryResultsCompleted()
        self._operation = new_get_query_results_step(
            step_type="BigQueryGetQueryResults",
            step_input_type=GetQueryResultsInput,
            annotations={
                "groupId": "google-bigquery",
                "groupLabel": "BigQuery",
                "explanation": "Read one result page for a query job.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            completed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "BigQueryGetQueryResultsPython"

    def get_steps(self) -> dex.StepList[GetQueryResultsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
