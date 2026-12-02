# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Databricks read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.databricks import (
    CancelJobRunInput,
    CancelledJobRun,
    Connection,
    CreateJobInput,
    DeletedJob,
    DeleteJobInput,
    GetJobInput,
    JobPage,
    JobRunPage,
    JobSummary,
    ListJobRunsInput,
    ListJobsInput,
    RunJobInput,
    StartedJobRun,
    UpdateJobNameInput,
    new_cancel_job_run_step,
    new_create_job_step,
    new_delete_job_step,
    new_get_job_step,
    new_list_job_runs_step,
    new_list_jobs_step,
    new_run_job_step,
    new_update_job_name_step,
)

CONNECTION_NAME = "databricks"


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the created result."
class _CreateJobCompleted(dex.Step[MutationResult[JobSummary]]):
    def get_step_type(self) -> str:
        return "DatabricksCreateJobCompleted"

    def execute(self, context: dex.Context, input: MutationResult[JobSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateJobFlow(dex.Flow[CreateJobInput]):
    """Create a notebook job on a Databricks cluster."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateJobCompleted()
        self._operation = new_create_job_step(
            step_type="DatabricksCreateJob",
            step_input_type=CreateJobInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "Create a notebook job on a Databricks cluster.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksCreateJobPython"

    def get_steps(self) -> dex.StepList[CreateJobInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the updated result."
class _UpdateJobNameCompleted(dex.Step[MutationResult[JobSummary]]):
    def get_step_type(self) -> str:
        return "DatabricksUpdateJobNameCompleted"

    def execute(self, context: dex.Context, input: MutationResult[JobSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateJobNameFlow(dex.Flow[UpdateJobNameInput]):
    """Replace the name of a Databricks job."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateJobNameCompleted()
        self._operation = new_update_job_name_step(
            step_type="DatabricksUpdateJobName",
            step_input_type=UpdateJobNameInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "Replace the name of a Databricks job.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksUpdateJobNamePython"

    def get_steps(self) -> dex.StepList[UpdateJobNameInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the deleted result."
class _DeleteJobCompleted(dex.Step[MutationResult[DeletedJob]]):
    def get_step_type(self) -> str:
        return "DatabricksDeleteJobCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedJob]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteJobFlow(dex.Flow[DeleteJobInput]):
    """Delete a saved Databricks job by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteJobCompleted()
        self._operation = new_delete_job_step(
            step_type="DatabricksDeleteJob",
            step_input_type=DeleteJobInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "Delete a saved Databricks job by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksDeleteJobPython"

    def get_steps(self) -> dex.StepList[DeleteJobInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the listed result."
class _ListJobsCompleted(dex.Step[QueryResult[JobPage]]):
    def get_step_type(self) -> str:
        return "DatabricksListJobsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[JobPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListJobsFlow(dex.Flow[ListJobsInput]):
    """List one page of jobs and their names."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListJobsCompleted()
        self._operation = new_list_jobs_step(
            step_type="DatabricksListJobs",
            step_input_type=ListJobsInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "List one page of jobs and their names.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksListJobsPython"

    def get_steps(self) -> dex.StepList[ListJobsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the found result."
class _GetJobCompleted(dex.Step[QueryResult[JobSummary]]):
    def get_step_type(self) -> str:
        return "DatabricksGetJobCompleted"

    def execute(self, context: dex.Context, input: QueryResult[JobSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetJobFlow(dex.Flow[GetJobInput]):
    """Read a Databricks job ID and name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetJobCompleted()
        self._operation = new_get_job_step(
            step_type="DatabricksGetJob",
            step_input_type=GetJobInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "Read a Databricks job ID and name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksGetJobPython"

    def get_steps(self) -> dex.StepList[GetJobInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the listed result."
class _ListJobRunsCompleted(dex.Step[QueryResult[JobRunPage]]):
    def get_step_type(self) -> str:
        return "DatabricksListJobRunsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[JobRunPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListJobRunsFlow(dex.Flow[ListJobRunsInput]):
    """List one page of runs for a Databricks job."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListJobRunsCompleted()
        self._operation = new_list_job_runs_step(
            step_type="DatabricksListJobRuns",
            step_input_type=ListJobRunsInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "List one page of runs for a Databricks job.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksListJobRunsPython"

    def get_steps(self) -> dex.StepList[ListJobRunsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the started result."
class _RunJobCompleted(dex.Step[MutationResult[StartedJobRun]]):
    def get_step_type(self) -> str:
        return "DatabricksRunJobCompleted"

    def execute(self, context: dex.Context, input: MutationResult[StartedJobRun]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RunJobFlow(dex.Flow[RunJobInput]):
    """Start a Databricks job using the Dex call ID as a repeat token."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RunJobCompleted()
        self._operation = new_run_job_step(
            step_type="DatabricksRunJob",
            step_input_type=RunJobInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "Start a Databricks job using the Dex call ID as a repeat token.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            started=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksRunJobPython"

    def get_steps(self) -> dex.StepList[RunJobInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:databricks group-label:"Databricks"
# dex:explanation text:"Return the cancelled result."
class _CancelJobRunCompleted(dex.Step[MutationResult[CancelledJobRun]]):
    def get_step_type(self) -> str:
        return "DatabricksCancelJobRunCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CancelledJobRun]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelJobRunFlow(dex.Flow[CancelJobRunInput]):
    """Ask Databricks to cancel a job run."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelJobRunCompleted()
        self._operation = new_cancel_job_run_step(
            step_type="DatabricksCancelJobRun",
            step_input_type=CancelJobRunInput,
            annotations={
                "groupId": "databricks",
                "groupLabel": "Databricks",
                "explanation": "Ask Databricks to cancel a job run.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            cancelled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "DatabricksCancelJobRunPython"

    def get_steps(self) -> dex.StepList[CancelJobRunInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
