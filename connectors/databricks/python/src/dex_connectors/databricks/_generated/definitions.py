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

CONNECTOR_ID = "databricks"
PROVIDER = "databricks"
GET_JOB_RUN_OPERATION_ID = "getJobRun"
CREATE_JOB_OPERATION_ID = "createJob"
UPDATE_JOB_NAME_OPERATION_ID = "updateJobName"
DELETE_JOB_OPERATION_ID = "deleteJob"
LIST_JOBS_OPERATION_ID = "listJobs"
GET_JOB_OPERATION_ID = "getJob"
LIST_JOB_RUNS_OPERATION_ID = "listJobRuns"
RUN_JOB_OPERATION_ID = "runJob"
CANCEL_JOB_RUN_OPERATION_ID = "cancelJobRun"
CANCELLED = "cancelled"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
STARTED = "started"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_JOB_RUN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_JOB_RUN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Databricks returned the job run.", False),
        BranchDefinition(NOT_FOUND, "Databricks did not expose the job run.", True),
        BranchDefinition(PROVIDER_REJECTED, "Databricks conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Databricks returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_JOB_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_JOB_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Databricks created the job and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Databricks definitively rejected job creation.", True),
        BranchDefinition(UNCERTAIN, "A job may have been created but no job ID was confirmed after bounded sends.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_JOB_NAME_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_JOB_NAME_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Databricks accepted the name replacement.", False),
        BranchDefinition(NOT_FOUND, "Databricks found no accessible job with that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Databricks definitively rejected the update.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_JOB_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_JOB_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Databricks removed the job.", False),
        BranchDefinition(NOT_FOUND, "Databricks found no accessible job with that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Databricks definitively rejected deletion.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_JOBS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_JOBS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Databricks returned a job page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Databricks rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Databricks returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_JOB_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_JOB_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Databricks returned the job.", False),
        BranchDefinition(NOT_FOUND, "Databricks did not expose the job.", True),
        BranchDefinition(PROVIDER_REJECTED, "Databricks rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Databricks returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_JOB_RUNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_JOB_RUNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Databricks returned a run page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Databricks rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Databricks returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

RUN_JOB_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RUN_JOB_OPERATION_ID),
    (
        BranchDefinition(STARTED, "Databricks returned the started run ID.", False),
        BranchDefinition(NOT_FOUND, "Databricks did not expose the job.", True),
        BranchDefinition(PROVIDER_REJECTED, "Databricks rejected the run request.", True),
        BranchDefinition(INVALID_RESPONSE, "Databricks returned an invalid run ID.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_JOB_RUN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_JOB_RUN_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "Databricks accepted the cancellation request.", False),
        BranchDefinition(NOT_FOUND, "Databricks did not expose the run.", True),
        BranchDefinition(PROVIDER_REJECTED, "Databricks rejected cancellation.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
