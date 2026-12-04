# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Teamwork read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.teamwork import (
    Connection,
    CreateProjectInput,
    CreateTaskInput,
    DeleteTaskInput,
    DeleteTaskOutput,
    GetProjectInput,
    ListProjectsInput,
    ListTasksInput,
    ProjectID,
    ProjectPage,
    ProjectSummary,
    TaskPage,
    TaskSummary,
    UpdateProjectInput,
    UpdateTaskInput,
    new_create_project_step,
    new_create_task_step,
    new_delete_task_step,
    new_get_project_step,
    new_list_projects_step,
    new_list_tasks_step,
    new_update_project_step,
    new_update_task_step,
)

CONNECTION_NAME = "teamwork"


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the listed result."
class _ListTasksCompleted(dex.Step[QueryResult[TaskPage]]):
    def get_step_type(self) -> str:
        return "TeamworkListTasksCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TaskPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTasksFlow(dex.Flow[ListTasksInput]):
    """List one page of Teamwork task summaries."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTasksCompleted()
        self._operation = new_list_tasks_step(
            step_type="TeamworkListTasks",
            step_input_type=ListTasksInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "List one page of Teamwork task summaries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkListTasksPython"

    def get_steps(self) -> dex.StepList[ListTasksInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the created result."
class _CreateTaskCompleted(dex.Step[MutationResult[TaskSummary]]):
    def get_step_type(self) -> str:
        return "TeamworkCreateTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TaskSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTaskFlow(dex.Flow[CreateTaskInput]):
    """Create one task in a Teamwork task list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTaskCompleted()
        self._operation = new_create_task_step(
            step_type="TeamworkCreateTask",
            step_input_type=CreateTaskInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "Create one task in a Teamwork task list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkCreateTaskPython"

    def get_steps(self) -> dex.StepList[CreateTaskInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the updated result."
class _UpdateTaskCompleted(dex.Step[MutationResult[TaskSummary]]):
    def get_step_type(self) -> str:
        return "TeamworkUpdateTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TaskSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTaskFlow(dex.Flow[UpdateTaskInput]):
    """Replace the name of a Teamwork task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateTaskCompleted()
        self._operation = new_update_task_step(
            step_type="TeamworkUpdateTask",
            step_input_type=UpdateTaskInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "Replace the name of a Teamwork task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkUpdateTaskPython"

    def get_steps(self) -> dex.StepList[UpdateTaskInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the deleted result."
class _DeleteTaskCompleted(dex.Step[MutationResult[DeleteTaskOutput]]):
    def get_step_type(self) -> str:
        return "TeamworkDeleteTaskCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteTaskOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTaskFlow(dex.Flow[DeleteTaskInput]):
    """Delete a Teamwork task by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTaskCompleted()
        self._operation = new_delete_task_step(
            step_type="TeamworkDeleteTask",
            step_input_type=DeleteTaskInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "Delete a Teamwork task by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkDeleteTaskPython"

    def get_steps(self) -> dex.StepList[DeleteTaskInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the listed result."
class _ListProjectsCompleted(dex.Step[QueryResult[ProjectPage]]):
    def get_step_type(self) -> str:
        return "TeamworkListProjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProjectsFlow(dex.Flow[ListProjectsInput]):
    """List one page of Teamwork project summaries."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProjectsCompleted()
        self._operation = new_list_projects_step(
            step_type="TeamworkListProjects",
            step_input_type=ListProjectsInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "List one page of Teamwork project summaries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkListProjectsPython"

    def get_steps(self) -> dex.StepList[ListProjectsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the found result."
class _GetProjectCompleted(dex.Step[QueryResult[ProjectSummary]]):
    def get_step_type(self) -> str:
        return "TeamworkGetProjectCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProjectSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProjectFlow(dex.Flow[GetProjectInput]):
    """Read the identity, name, and status of a Teamwork project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProjectCompleted()
        self._operation = new_get_project_step(
            step_type="TeamworkGetProject",
            step_input_type=GetProjectInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "Read the identity, name, and status of a Teamwork project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkGetProjectPython"

    def get_steps(self) -> dex.StepList[GetProjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the created result."
class _CreateProjectCompleted(dex.Step[MutationResult[ProjectID]]):
    def get_step_type(self) -> str:
        return "TeamworkCreateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectID]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProjectFlow(dex.Flow[CreateProjectInput]):
    """Create one Teamwork project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProjectCompleted()
        self._operation = new_create_project_step(
            step_type="TeamworkCreateProject",
            step_input_type=CreateProjectInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "Create one Teamwork project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkCreateProjectPython"

    def get_steps(self) -> dex.StepList[CreateProjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:teamwork group-label:"Teamwork"
# dex:explanation text:"Return the updated result."
class _UpdateProjectCompleted(dex.Step[MutationResult[ProjectID]]):
    def get_step_type(self) -> str:
        return "TeamworkUpdateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProjectID]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProjectFlow(dex.Flow[UpdateProjectInput]):
    """Replace the name of a Teamwork project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProjectCompleted()
        self._operation = new_update_project_step(
            step_type="TeamworkUpdateProject",
            step_input_type=UpdateProjectInput,
            annotations={
                "groupId": "teamwork",
                "groupLabel": "Teamwork",
                "explanation": "Replace the name of a Teamwork project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "TeamworkUpdateProjectPython"

    def get_steps(self) -> dex.StepList[UpdateProjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
