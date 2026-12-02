# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "google-bigquery"
PROVIDER = "google-bigquery"
GET_DATASET_OPERATION_ID = "getDataset"
LIST_TABLES_OPERATION_ID = "listTables"
GET_TABLE_OPERATION_ID = "getTable"
LIST_TABLE_ROWS_OPERATION_ID = "listTableRows"
RUN_READ_QUERY_OPERATION_ID = "runReadQuery"
GET_QUERY_RESULTS_OPERATION_ID = "getQueryResults"
LIST_DATASETS_OPERATION_ID = "listDatasets"
COMPLETED = "completed"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PENDING = "pending"
PROVIDER_REJECTED = "providerRejected"

GET_DATASET_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DATASET_OPERATION_ID),
    (
        BranchDefinition(FOUND, "BigQuery returned the dataset.", False),
        BranchDefinition(NOT_FOUND, "The dataset was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "BigQuery rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "BigQuery returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Dataset identity or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TABLES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TABLES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "BigQuery returned the table page.", False),
        BranchDefinition(NOT_FOUND, "The dataset was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "BigQuery rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "BigQuery returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Dataset or page input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TABLE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TABLE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "BigQuery returned the table.", False),
        BranchDefinition(NOT_FOUND, "The table was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "BigQuery rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "BigQuery returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Table identity or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TABLE_ROWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TABLE_ROWS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "BigQuery returned table rows.", False),
        BranchDefinition(NOT_FOUND, "The table was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "BigQuery rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "BigQuery returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Table or page input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

RUN_READ_QUERY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, RUN_READ_QUERY_OPERATION_ID),
    (
        BranchDefinition(COMPLETED, "BigQuery returned completed query results.", False),
        BranchDefinition(PENDING, "BigQuery created a job still running.", True),
        BranchDefinition(PROVIDER_REJECTED, "BigQuery rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "BigQuery returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Query input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_QUERY_RESULTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_QUERY_RESULTS_OPERATION_ID),
    (
        BranchDefinition(COMPLETED, "BigQuery returned query results.", False),
        BranchDefinition(PENDING, "The query job is still running.", True),
        BranchDefinition(NOT_FOUND, "The query job was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "BigQuery rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "BigQuery returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Job or page input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DATASETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DATASETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "BigQuery returned the selected dataset page.", False),
        BranchDefinition(PROVIDER_REJECTED, "BigQuery conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "BigQuery returned malformed or oversized dataset JSON.", True),
        BranchDefinition(DEFECT, "Local project or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
