# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetJobRunInput selects a job run by its non-secret Databricks ID.
@dataclass(frozen=True, slots=True)
class GetJobRunInput:
    # RunID is the ID shown in Databricks JobRuns or returned by the API.
    run_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'runId'})


setattr(GetJobRunInput, '__module__', 'dex_connectors.databricks.models')


# JobRunStatus excludes task details and other workspace metadata.
@dataclass(frozen=True, slots=True)
class JobRunStatus:
    # ID is the Databricks job run ID.
    id: str = ''
    # ResultState is the terminal result state, empty for nonterminal runs.
    result_state: str = _dataclass_field(default='', metadata={'dex_json_name': 'resultState'})
    # Status is the current run state, such as RUNNING.
    status: str = ''


setattr(JobRunStatus, '__module__', 'dex_connectors.databricks.models')


# CreateJobInput creates one notebook job on an existing cluster.
@dataclass(frozen=True, slots=True)
class CreateJobInput:
    # Name is the visible job name, 1 to 255 Unicode characters.
    name: str = ''
    # NotebookPath is the absolute workspace notebook path, starting with /.
    notebook_path: str = _dataclass_field(default='', metadata={'dex_json_name': 'notebookPath'})
    # ExistingClusterID is the cluster identifier copied from Compute in the workspace.
    existing_cluster_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'existingClusterId'})


setattr(CreateJobInput, '__module__', 'dex_connectors.databricks.models')


# JobSummary exposes a job's ID and name without its task settings or workspace metadata.
@dataclass(frozen=True, slots=True)
class JobSummary:
    # ID is the decimal Databricks job ID.
    id: str = ''
    # Name is the job name.
    name: str = ''


setattr(JobSummary, '__module__', 'dex_connectors.databricks.models')


# UpdateJobNameInput replaces only a saved job's visible name.
@dataclass(frozen=True, slots=True)
class UpdateJobNameInput:
    # JobID is the decimal ID of the saved job.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # Name is the complete replacement job name, 1 to 255 UTF-8 bytes.
    name: str = ''


setattr(UpdateJobNameInput, '__module__', 'dex_connectors.databricks.models')


# DeleteJobInput selects a saved job by immutable ID.
@dataclass(frozen=True, slots=True)
class DeleteJobInput:
    # JobID is the decimal ID of the saved job.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})


setattr(DeleteJobInput, '__module__', 'dex_connectors.databricks.models')


# DeletedJob identifies the saved job removed by Databricks.
@dataclass(frozen=True, slots=True)
class DeletedJob:
    # ID is the decimal job ID.
    id: str = ''


setattr(DeletedJob, '__module__', 'dex_connectors.databricks.models')


# ListJobsInput selects one page of jobs. Empty fields use the provider's first page and default size.
@dataclass(frozen=True, slots=True)
class ListJobsInput:
    # Name filters by exact job name, ignoring case. Blank includes all visible jobs.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageToken is the opaque continuation returned by a prior page. Blank starts at the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})
    # Limit is a page size from 1 through 100. Zero uses the Databricks default of 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListJobsInput, '__module__', 'dex_connectors.databricks.models')


# JobPage is one bounded page of jobs.
@dataclass(frozen=True, slots=True)
class JobPage:
    # Jobs is empty when no jobs match.
    jobs: tuple[JobSummary, ...] = ()
    # NextPageToken is blank after the last page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'jobs', _replace_nil_slices(self.jobs, 1))


JobPage.__annotations__['jobs'] = tuple[JobSummary, ...] | None
JobPage.__dataclass_fields__['jobs'].type = tuple[JobSummary, ...] | None
setattr(JobPage, '__module__', 'dex_connectors.databricks.models')


# GetJobInput identifies one job by its decimal ID.
@dataclass(frozen=True, slots=True)
class GetJobInput:
    # JobID is the numeric ID shown under Jobs & Pipelines.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})


setattr(GetJobInput, '__module__', 'dex_connectors.databricks.models')


# ListJobRunsInput selects one page of runs for one job.
@dataclass(frozen=True, slots=True)
class ListJobRunsInput:
    # JobID identifies the job whose runs are listed.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # PageToken is a continuation returned by the previous page; blank starts at the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})
    # Limit is a page size from 1 through 25; zero uses the provider default of 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListJobRunsInput, '__module__', 'dex_connectors.databricks.models')


# JobRunPage contains bounded run summaries and the next-page token.
@dataclass(frozen=True, slots=True)
class JobRunPage:
    # Runs contains this page of runs, possibly empty.
    runs: tuple[JobRunStatus, ...] = ()
    # NextPageToken is blank after the last page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'runs', _replace_nil_slices(self.runs, 1))


JobRunPage.__annotations__['runs'] = tuple[JobRunStatus, ...] | None
JobRunPage.__dataclass_fields__['runs'].type = tuple[JobRunStatus, ...] | None
setattr(JobRunPage, '__module__', 'dex_connectors.databricks.models')


# RunJobInput identifies a saved job to start with its stored parameters.
@dataclass(frozen=True, slots=True)
class RunJobInput:
    # JobID is the decimal job ID shown under Jobs & Pipelines.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})


setattr(RunJobInput, '__module__', 'dex_connectors.databricks.models')


# StartedJobRun identifies the run accepted by Databricks.
@dataclass(frozen=True, slots=True)
class StartedJobRun:
    # RunID is the decimal job run ID.
    run_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'runId'})


setattr(StartedJobRun, '__module__', 'dex_connectors.databricks.models')


# CancelJobRunInput selects a run to cancel.
@dataclass(frozen=True, slots=True)
class CancelJobRunInput:
    # RunID is the decimal run ID shown on the job's Runs page.
    run_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'runId'})


setattr(CancelJobRunInput, '__module__', 'dex_connectors.databricks.models')


# CancelledJobRun identifies the run whose cancellation request was accepted.
@dataclass(frozen=True, slots=True)
class CancelledJobRun:
    # RunID is the requested decimal run ID.
    run_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'runId'})


setattr(CancelledJobRun, '__module__', 'dex_connectors.databricks.models')
