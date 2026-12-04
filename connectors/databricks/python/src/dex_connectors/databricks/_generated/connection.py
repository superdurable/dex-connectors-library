# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_JOB_RUN_DEFINITION, CREATE_JOB_DEFINITION, DELETE_JOB_DEFINITION, GET_JOB_DEFINITION, GET_JOB_RUN_DEFINITION, LIST_JOBS_DEFINITION, LIST_JOB_RUNS_DEFINITION, RUN_JOB_DEFINITION, UPDATE_JOB_NAME_DEFINITION
from ..models import CancelJobRunInput, CancelledJobRun, CreateJobInput, DeleteJobInput, DeletedJob, GetJobInput, GetJobRunInput, JobPage, JobRunPage, JobRunStatus, JobSummary, ListJobRunsInput, ListJobsInput, RunJobInput, StartedJobRun, UpdateJobNameInput

class Connection:

    __slots__ = ('_get_job_run', '_create_job', '_update_job_name', '_delete_job', '_list_jobs', '_get_job', '_list_job_runs', '_run_job', '_cancel_job_run', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_job_run: Query[GetJobRunInput, JobRunStatus],
        create_job: Mutation[CreateJobInput, JobSummary],
        update_job_name: Mutation[UpdateJobNameInput, JobSummary],
        delete_job: Mutation[DeleteJobInput, DeletedJob],
        list_jobs: Query[ListJobsInput, JobPage],
        get_job: Query[GetJobInput, JobSummary],
        list_job_runs: Query[ListJobRunsInput, JobRunPage],
        run_job: Mutation[RunJobInput, StartedJobRun],
        cancel_job_run: Mutation[CancelJobRunInput, CancelledJobRun],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_job_run is None or create_job is None or update_job_name is None or delete_job is None or list_jobs is None or get_job is None or list_job_runs is None or run_job is None or cancel_job_run is None:
            raise ValueError("Databricks connection provider and operations are required")
        if get_job_run.definition().operation != GET_JOB_RUN_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if create_job.definition().operation != CREATE_JOB_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if update_job_name.definition().operation != UPDATE_JOB_NAME_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if delete_job.definition().operation != DELETE_JOB_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if list_jobs.definition().operation != LIST_JOBS_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if get_job.definition().operation != GET_JOB_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if list_job_runs.definition().operation != LIST_JOB_RUNS_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if run_job.definition().operation != RUN_JOB_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        if cancel_job_run.definition().operation != CANCEL_JOB_RUN_DEFINITION.operation:
            raise ValueError("Databricks connection operation identity differs")
        self.reference = reference
        self._get_job_run = get_job_run
        self._create_job = create_job
        self._update_job_name = update_job_name
        self._delete_job = delete_job
        self._list_jobs = list_jobs
        self._get_job = get_job
        self._list_job_runs = list_job_runs
        self._run_job = run_job
        self._cancel_job_run = cancel_job_run
        self._client = client

    def get_job_run(self) -> Query[GetJobRunInput, JobRunStatus]:
        return self._get_job_run

    def create_job(self) -> Mutation[CreateJobInput, JobSummary]:
        return self._create_job

    def update_job_name(self) -> Mutation[UpdateJobNameInput, JobSummary]:
        return self._update_job_name

    def delete_job(self) -> Mutation[DeleteJobInput, DeletedJob]:
        return self._delete_job

    def list_jobs(self) -> Query[ListJobsInput, JobPage]:
        return self._list_jobs

    def get_job(self) -> Query[GetJobInput, JobSummary]:
        return self._get_job

    def list_job_runs(self) -> Query[ListJobRunsInput, JobRunPage]:
        return self._list_job_runs

    def run_job(self) -> Mutation[RunJobInput, StartedJobRun]:
        return self._run_job

    def cancel_job_run(self) -> Mutation[CancelJobRunInput, CancelledJobRun]:
        return self._cancel_job_run

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "databricks.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Databricks connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.databricks.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Databricks client is required")
    return Connection(reference, client.get_job_run(), client.create_job(), client.update_job_name(), client.delete_job(), client.list_jobs(), client.get_job(), client.list_job_runs(), client.run_job(), client.cancel_job_run(), client)

setattr(new_connection, '__module__', 'dex_connectors.databricks.connection')


def new_connection_with_operations(
    get_job_run: Query[GetJobRunInput, JobRunStatus],
    create_job: Mutation[CreateJobInput, JobSummary],
    update_job_name: Mutation[UpdateJobNameInput, JobSummary],
    delete_job: Mutation[DeleteJobInput, DeletedJob],
    list_jobs: Query[ListJobsInput, JobPage],
    get_job: Query[GetJobInput, JobSummary],
    list_job_runs: Query[ListJobRunsInput, JobRunPage],
    run_job: Mutation[RunJobInput, StartedJobRun],
    cancel_job_run: Mutation[CancelJobRunInput, CancelledJobRun],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_job_run, create_job, update_job_name, delete_job, list_jobs, get_job, list_job_runs, run_job, cancel_job_run)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.databricks.connection')


class CredentialMaterialError(ValueError):
    "Stored Databricks credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Databricks stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Databricks stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Databricks credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Databricks credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Databricks connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Databricks project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Databricks project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.databricks.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Databricks configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Databricks configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Databricks configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Databricks configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Databricks configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
