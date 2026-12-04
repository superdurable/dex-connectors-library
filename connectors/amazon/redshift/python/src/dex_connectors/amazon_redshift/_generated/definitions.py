# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "amazon-redshift"
PROVIDER = "amazon-redshift"
GET_STATEMENT_RESULT_OPERATION_ID = "getStatementResult"
EXECUTE_STATEMENT_OPERATION_ID = "executeStatement"
DESCRIBE_STATEMENT_OPERATION_ID = "describeStatement"
LIST_STATEMENTS_OPERATION_ID = "listStatements"
CANCEL_STATEMENT_OPERATION_ID = "cancelStatement"
CANCELED = "canceled"
DEFECT = "defect"
DESCRIBED = "described"
FETCHED = "fetched"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MISSING = "missing"
NOT_CANCELED = "notCanceled"
PROVIDER_REJECTED = "providerRejected"
SUBMITTED = "submitted"

GET_STATEMENT_RESULT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_STATEMENT_RESULT_OPERATION_ID),
    (
        BranchDefinition(FETCHED, "Redshift returned the statement result page.", False),
        BranchDefinition(MISSING, "Redshift does not retain the specified statement result.", True),
        BranchDefinition(PROVIDER_REJECTED, "Redshift conclusively rejected the lookup or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Redshift returned malformed or oversized result JSON.", True),
        BranchDefinition(DEFECT, "The statement ID, endpoint, Region, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

EXECUTE_STATEMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, EXECUTE_STATEMENT_OPERATION_ID),
    (
        BranchDefinition(SUBMITTED, "Redshift accepted the SQL statement.", False),
        BranchDefinition(PROVIDER_REJECTED, "Redshift conclusively rejected the submission.", True),
        BranchDefinition(INVALID_RESPONSE, "Redshift returned malformed or oversized submission JSON.", True),
        BranchDefinition(DEFECT, "The workgroup or SQL input or connection settings are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DESCRIBE_STATEMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, DESCRIBE_STATEMENT_OPERATION_ID),
    (
        BranchDefinition(DESCRIBED, "Redshift returned the statement status.", False),
        BranchDefinition(MISSING, "Redshift does not retain the statement.", True),
        BranchDefinition(PROVIDER_REJECTED, "Redshift conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Redshift returned malformed or oversized status JSON.", True),
        BranchDefinition(DEFECT, "The statement ID or connection settings are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_STATEMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_STATEMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Redshift returned a statement page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Redshift conclusively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Redshift returned malformed or oversized list JSON.", True),
        BranchDefinition(DEFECT, "The page input or connection settings are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CANCEL_STATEMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_STATEMENT_OPERATION_ID),
    (
        BranchDefinition(CANCELED, "Redshift accepted the cancellation.", False),
        BranchDefinition(NOT_CANCELED, "The statement was not running or could not be canceled.", True),
        BranchDefinition(MISSING, "Redshift does not retain the statement.", True),
        BranchDefinition(PROVIDER_REJECTED, "Redshift conclusively rejected the cancellation.", True),
        BranchDefinition(INVALID_RESPONSE, "Redshift returned malformed or oversized cancellation JSON.", True),
        BranchDefinition(DEFECT, "The statement ID or connection settings are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
