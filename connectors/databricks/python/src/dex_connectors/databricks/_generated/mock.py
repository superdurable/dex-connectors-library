# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancelJobRunInput, CancelledJobRun, CreateJobInput, DeleteJobInput, DeletedJob, GetJobInput, GetJobRunInput, JobPage, JobRunPage, JobRunStatus, JobSummary, ListJobRunsInput, ListJobsInput, RunJobInput, StartedJobRun, UpdateJobNameInput
from .definitions import CONNECTOR_ID, CANCELLED, CANCEL_JOB_RUN_DEFINITION, CREATED, CREATE_JOB_DEFINITION, DEFECT, DELETED, DELETE_JOB_DEFINITION, FOUND, GET_JOB_DEFINITION, GET_JOB_RUN_DEFINITION, INVALID_RESPONSE, LISTED, LIST_JOBS_DEFINITION, LIST_JOB_RUNS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RUN_JOB_DEFINITION, STARTED, UNCERTAIN, UPDATED, UPDATE_JOB_NAME_DEFINITION

def get_job_run_found(value: JobRunStatus, failure: Failure | None = None) -> Case[JobRunStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_job_run_found, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_run_not_found(value: JobRunStatus, failure: Failure | None = None) -> Case[JobRunStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_job_run_not_found, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_run_provider_rejected(value: JobRunStatus, failure: Failure | None = None) -> Case[JobRunStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_job_run_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_run_invalid_response(value: JobRunStatus, failure: Failure | None = None) -> Case[JobRunStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_job_run_invalid_response, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_run_defect(value: JobRunStatus, failure: Failure | None = None) -> Case[JobRunStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_job_run_defect, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_run_retry(failure: Failure, after_seconds: float = 0) -> Case[JobRunStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_job_run_retry, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_run_found_default() -> Case[JobRunStatus]:
    return Case.branch_result(FOUND, JobRunStatus(id='455644833', result_state='', status='RUNNING'))

setattr(get_job_run_found_default, '__module__', "dex_connectors.databricks.databricksmock")

def create_job_created(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_job_created, '__module__', "dex_connectors.databricks.databricksmock")

def create_job_provider_rejected(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_job_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def create_job_uncertain(value: JobSummary, failure: Failure) -> Case[JobSummary]:
    return Case.uncertain(value, failure)

setattr(create_job_uncertain, '__module__', "dex_connectors.databricks.databricksmock")

def create_job_defect(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_job_defect, '__module__', "dex_connectors.databricks.databricksmock")

def create_job_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_job_retry, '__module__', "dex_connectors.databricks.databricksmock")

def create_job_notebook_job_created() -> Case[JobSummary]:
    return Case.branch_result(CREATED, JobSummary(id='123', name='Dex example job'))

setattr(create_job_notebook_job_created, '__module__', "dex_connectors.databricks.databricksmock")

def update_job_name_updated(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_job_name_updated, '__module__', "dex_connectors.databricks.databricksmock")

def update_job_name_not_found(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_job_name_not_found, '__module__', "dex_connectors.databricks.databricksmock")

def update_job_name_provider_rejected(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_job_name_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def update_job_name_defect(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_job_name_defect, '__module__', "dex_connectors.databricks.databricksmock")

def update_job_name_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_job_name_retry, '__module__', "dex_connectors.databricks.databricksmock")

def update_job_name_job_renamed() -> Case[JobSummary]:
    return Case.branch_result(UPDATED, JobSummary(id='123', name='Dex renamed job'))

setattr(update_job_name_job_renamed, '__module__', "dex_connectors.databricks.databricksmock")

def delete_job_deleted(value: DeletedJob, failure: Failure | None = None) -> Case[DeletedJob]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_job_deleted, '__module__', "dex_connectors.databricks.databricksmock")

def delete_job_not_found(value: DeletedJob, failure: Failure | None = None) -> Case[DeletedJob]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_job_not_found, '__module__', "dex_connectors.databricks.databricksmock")

def delete_job_provider_rejected(value: DeletedJob, failure: Failure | None = None) -> Case[DeletedJob]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_job_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def delete_job_defect(value: DeletedJob, failure: Failure | None = None) -> Case[DeletedJob]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_job_defect, '__module__', "dex_connectors.databricks.databricksmock")

def delete_job_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedJob]:
    return Case.retry(failure, after_seconds)

setattr(delete_job_retry, '__module__', "dex_connectors.databricks.databricksmock")

def delete_job_job_deleted() -> Case[DeletedJob]:
    return Case.branch_result(DELETED, DeletedJob(id='123'))

setattr(delete_job_job_deleted, '__module__', "dex_connectors.databricks.databricksmock")

def list_jobs_listed(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_jobs_listed, '__module__', "dex_connectors.databricks.databricksmock")

def list_jobs_provider_rejected(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_jobs_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def list_jobs_invalid_response(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_jobs_invalid_response, '__module__', "dex_connectors.databricks.databricksmock")

def list_jobs_defect(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_jobs_defect, '__module__', "dex_connectors.databricks.databricksmock")

def list_jobs_retry(failure: Failure, after_seconds: float = 0) -> Case[JobPage]:
    return Case.retry(failure, after_seconds)

setattr(list_jobs_retry, '__module__', "dex_connectors.databricks.databricksmock")

def list_jobs_listed_default() -> Case[JobPage]:
    return Case.branch_result(LISTED, JobPage(jobs=(JobSummary(id='11223344', name='Example job'),), next_page_token=''))

setattr(list_jobs_listed_default, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_found(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_job_found, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_not_found(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_job_not_found, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_provider_rejected(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_job_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_invalid_response(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_job_invalid_response, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_defect(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_job_defect, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_job_retry, '__module__', "dex_connectors.databricks.databricksmock")

def get_job_found_default() -> Case[JobSummary]:
    return Case.branch_result(FOUND, JobSummary(id='11223344', name='Example job'))

setattr(get_job_found_default, '__module__', "dex_connectors.databricks.databricksmock")

def list_job_runs_listed(value: JobRunPage, failure: Failure | None = None) -> Case[JobRunPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_job_runs_listed, '__module__', "dex_connectors.databricks.databricksmock")

def list_job_runs_provider_rejected(value: JobRunPage, failure: Failure | None = None) -> Case[JobRunPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_job_runs_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def list_job_runs_invalid_response(value: JobRunPage, failure: Failure | None = None) -> Case[JobRunPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_job_runs_invalid_response, '__module__', "dex_connectors.databricks.databricksmock")

def list_job_runs_defect(value: JobRunPage, failure: Failure | None = None) -> Case[JobRunPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_job_runs_defect, '__module__', "dex_connectors.databricks.databricksmock")

def list_job_runs_retry(failure: Failure, after_seconds: float = 0) -> Case[JobRunPage]:
    return Case.retry(failure, after_seconds)

setattr(list_job_runs_retry, '__module__', "dex_connectors.databricks.databricksmock")

def list_job_runs_listed_default() -> Case[JobRunPage]:
    return Case.branch_result(LISTED, JobRunPage(runs=(JobRunStatus(id='455644833', result_state='', status='RUNNING'),), next_page_token=''))

setattr(list_job_runs_listed_default, '__module__', "dex_connectors.databricks.databricksmock")

def run_job_started(value: StartedJobRun, failure: Failure | None = None) -> Case[StartedJobRun]:
    return Case.branch_result(STARTED, value, failure)

setattr(run_job_started, '__module__', "dex_connectors.databricks.databricksmock")

def run_job_not_found(value: StartedJobRun, failure: Failure | None = None) -> Case[StartedJobRun]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(run_job_not_found, '__module__', "dex_connectors.databricks.databricksmock")

def run_job_provider_rejected(value: StartedJobRun, failure: Failure | None = None) -> Case[StartedJobRun]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(run_job_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def run_job_invalid_response(value: StartedJobRun, failure: Failure | None = None) -> Case[StartedJobRun]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(run_job_invalid_response, '__module__', "dex_connectors.databricks.databricksmock")

def run_job_defect(value: StartedJobRun, failure: Failure | None = None) -> Case[StartedJobRun]:
    return Case.branch_result(DEFECT, value, failure)

setattr(run_job_defect, '__module__', "dex_connectors.databricks.databricksmock")

def run_job_retry(failure: Failure, after_seconds: float = 0) -> Case[StartedJobRun]:
    return Case.retry(failure, after_seconds)

setattr(run_job_retry, '__module__', "dex_connectors.databricks.databricksmock")

def run_job_started_default() -> Case[StartedJobRun]:
    return Case.branch_result(STARTED, StartedJobRun(run_id='455644833'))

setattr(run_job_started_default, '__module__', "dex_connectors.databricks.databricksmock")

def cancel_job_run_cancelled(value: CancelledJobRun, failure: Failure | None = None) -> Case[CancelledJobRun]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_job_run_cancelled, '__module__', "dex_connectors.databricks.databricksmock")

def cancel_job_run_not_found(value: CancelledJobRun, failure: Failure | None = None) -> Case[CancelledJobRun]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_job_run_not_found, '__module__', "dex_connectors.databricks.databricksmock")

def cancel_job_run_provider_rejected(value: CancelledJobRun, failure: Failure | None = None) -> Case[CancelledJobRun]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_job_run_provider_rejected, '__module__', "dex_connectors.databricks.databricksmock")

def cancel_job_run_defect(value: CancelledJobRun, failure: Failure | None = None) -> Case[CancelledJobRun]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_job_run_defect, '__module__', "dex_connectors.databricks.databricksmock")

def cancel_job_run_retry(failure: Failure, after_seconds: float = 0) -> Case[CancelledJobRun]:
    return Case.retry(failure, after_seconds)

setattr(cancel_job_run_retry, '__module__', "dex_connectors.databricks.databricksmock")

def cancel_job_run_cancelled_default() -> Case[CancelledJobRun]:
    return Case.branch_result(CANCELLED, CancelledJobRun(run_id='455644833'))

setattr(cancel_job_run_cancelled_default, '__module__', "dex_connectors.databricks.databricksmock")


class Mock:

    def __init__(self, connection_name: str = "databricks") -> None:
        self.get_job_run_script: Query[GetJobRunInput, JobRunStatus] = Query(GET_JOB_RUN_DEFINITION)
        self.get_job_run_script.default(get_job_run_found_default())
        self.create_job_script: Mutation[CreateJobInput, JobSummary] = Mutation(CREATE_JOB_DEFINITION)
        self.create_job_script.default(create_job_notebook_job_created())
        self.update_job_name_script: Mutation[UpdateJobNameInput, JobSummary] = Mutation(UPDATE_JOB_NAME_DEFINITION)
        self.update_job_name_script.default(update_job_name_job_renamed())
        self.delete_job_script: Mutation[DeleteJobInput, DeletedJob] = Mutation(DELETE_JOB_DEFINITION)
        self.delete_job_script.default(delete_job_job_deleted())
        self.list_jobs_script: Query[ListJobsInput, JobPage] = Query(LIST_JOBS_DEFINITION)
        self.list_jobs_script.default(list_jobs_listed_default())
        self.get_job_script: Query[GetJobInput, JobSummary] = Query(GET_JOB_DEFINITION)
        self.get_job_script.default(get_job_found_default())
        self.list_job_runs_script: Query[ListJobRunsInput, JobRunPage] = Query(LIST_JOB_RUNS_DEFINITION)
        self.list_job_runs_script.default(list_job_runs_listed_default())
        self.run_job_script: Mutation[RunJobInput, StartedJobRun] = Mutation(RUN_JOB_DEFINITION)
        self.run_job_script.default(run_job_started_default())
        self.cancel_job_run_script: Mutation[CancelJobRunInput, CancelledJobRun] = Mutation(CANCEL_JOB_RUN_DEFINITION)
        self.cancel_job_run_script.default(cancel_job_run_cancelled_default())
        self._connection = new_connection_with_operations(
            get_job_run=self.get_job_run_script,
            create_job=self.create_job_script,
            update_job_name=self.update_job_name_script,
            delete_job=self.delete_job_script,
            list_jobs=self.list_jobs_script,
            get_job=self.get_job_script,
            list_job_runs=self.list_job_runs_script,
            run_job=self.run_job_script,
            cancel_job_run=self.cancel_job_run_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.databricks.databricksmock")

__all__ = [
    "Mock",
    "get_job_run_found",
    "get_job_run_not_found",
    "get_job_run_provider_rejected",
    "get_job_run_invalid_response",
    "get_job_run_defect",
    "get_job_run_retry",
    "get_job_run_found_default",
    "create_job_created",
    "create_job_provider_rejected",
    "create_job_uncertain",
    "create_job_defect",
    "create_job_retry",
    "create_job_notebook_job_created",
    "update_job_name_updated",
    "update_job_name_not_found",
    "update_job_name_provider_rejected",
    "update_job_name_defect",
    "update_job_name_retry",
    "update_job_name_job_renamed",
    "delete_job_deleted",
    "delete_job_not_found",
    "delete_job_provider_rejected",
    "delete_job_defect",
    "delete_job_retry",
    "delete_job_job_deleted",
    "list_jobs_listed",
    "list_jobs_provider_rejected",
    "list_jobs_invalid_response",
    "list_jobs_defect",
    "list_jobs_retry",
    "list_jobs_listed_default",
    "get_job_found",
    "get_job_not_found",
    "get_job_provider_rejected",
    "get_job_invalid_response",
    "get_job_defect",
    "get_job_retry",
    "get_job_found_default",
    "list_job_runs_listed",
    "list_job_runs_provider_rejected",
    "list_job_runs_invalid_response",
    "list_job_runs_defect",
    "list_job_runs_retry",
    "list_job_runs_listed_default",
    "run_job_started",
    "run_job_not_found",
    "run_job_provider_rejected",
    "run_job_invalid_response",
    "run_job_defect",
    "run_job_retry",
    "run_job_started_default",
    "cancel_job_run_cancelled",
    "cancel_job_run_not_found",
    "cancel_job_run_provider_rejected",
    "cancel_job_run_defect",
    "cancel_job_run_retry",
    "cancel_job_run_cancelled_default",
]
