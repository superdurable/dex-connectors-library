# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List public Task identities or create, rename, and remove a test Task."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.wrike import (
    Connection,
    CreateTaskInput,
    DeleteTaskInput,
    ListTasksInput,
    TaskPage,
    TaskStatus,
    UpdateTaskInput,
    new_create_task_step,
    new_delete_task_step,
    new_list_tasks_step,
    new_update_task_step,
)

CONNECTION_NAME = "wrike"


@dataclass(frozen=True, slots=True)
class TaskLifecycleRequest:
    """A test folder, initial title, and replacement title."""

    folder_id: str = field(metadata={"dex_json_name": "folderId"})
    title: str
    updated_title: str = field(metadata={"dex_json_name": "updatedTitle"})


_REQUEST = dex.Attribute("wrike-test-task-request", TaskLifecycleRequest)


# dex:group group-id:wrike-task group-label:"Wrike Task"
# dex:explanation text:"Return the public Task identities on this page."
class _Listed(dex.Step[QueryResult[TaskPage]]):
    def execute(self, context: dex.Context, input: QueryResult[TaskPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:wrike-task group-label:"Wrike Task"
# dex:explanation text:"Persist the title and begin creating a disposable test task."
class _StartLifecycle(dex.Step[TaskLifecycleRequest]):
    def execute(self, context: dex.Context, input: TaskLifecycleRequest) -> dex.StepDecision:
        _REQUEST.set(context, input)
        return dex.go_to(dex.StepRef("CreateWrikeTestTask"), input)


# dex:group group-id:wrike-task group-label:"Wrike Task"
# dex:explanation text:"Rename the newly created Task by its provider ID."
class _Created(dex.Step[MutationResult[TaskStatus]]):
    def execute(self, context: dex.Context, input: MutationResult[TaskStatus]) -> dex.StepDecision:
        request = _REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("UpdateWrikeTestTask"), UpdateTaskInput(input.value.id, request.updated_title)
        )


# dex:group group-id:wrike-task group-label:"Wrike Task"
# dex:explanation text:"Remove the same test Task after its title is changed."
class _Updated(dex.Step[MutationResult[TaskStatus]]):
    def execute(self, context: dex.Context, input: MutationResult[TaskStatus]) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("DeleteWrikeTestTask"), DeleteTaskInput(input.value.id))


# dex:group group-id:wrike-task group-label:"Wrike Task"
# dex:explanation text:"Return the ID of the test Task that was removed."
class _Deleted(dex.Step[MutationResult[TaskStatus]]):
    def execute(self, context: dex.Context, input: MutationResult[TaskStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _create_input(request: TaskLifecycleRequest) -> CreateTaskInput:
    return CreateTaskInput(request.folder_id, request.title)


class TaskListingFlow(dex.Flow[ListTasksInput]):
    """List Tasks through the static Wrike connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind a page lookup to this connection."""
        self.complete = _Listed()
        self.list_tasks = new_list_tasks_step(
            step_type="ListWrikeExampleTasks",
            step_input_type=ListTasksInput,
            annotations={
                "groupId": "wrike-task",
                "groupLabel": "Wrike Task",
                "explanation": "Read one page of Task identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable listing Flow identity."""
        return "WrikeTaskListing"

    def get_steps(self) -> dex.StepList[ListTasksInput]:
        """Register the listing and its completion Step."""
        return dex.StepList.start_step(self.list_tasks).other_steps(self.complete)


class TaskLifecycleFlow(dex.Flow[TaskLifecycleRequest]):
    """Create, rename, and remove a disposable Task."""

    def __init__(self, connection: Connection) -> None:
        """Bind the three Task mutations to the static connection."""
        self.start = _StartLifecycle()
        self.created = _Created()
        self.updated = _Updated()
        self.deleted = _Deleted()
        self.create = new_create_task_step(
            step_type="CreateWrikeTestTask",
            step_input_type=TaskLifecycleRequest,
            annotations={
                "groupId": "wrike-task",
                "groupLabel": "Wrike Task",
                "explanation": "Create a disposable task in the supplied test folder.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_create_input,
            created=self.created,
        )
        self.update = new_update_task_step(
            step_type="UpdateWrikeTestTask",
            step_input_type=UpdateTaskInput,
            annotations={
                "groupId": "wrike-task",
                "groupLabel": "Wrike Task",
                "explanation": "Set the title on the newly created Task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self.updated,
        )
        self.delete = new_delete_task_step(
            step_type="DeleteWrikeTestTask",
            step_input_type=DeleteTaskInput,
            annotations={
                "groupId": "wrike-task",
                "groupLabel": "Wrike Task",
                "explanation": "Delete the disposable Task by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self.deleted,
        )

    def get_flow_type(self) -> str:
        """Return the stable lifecycle Flow identity."""
        return "WrikeTestTaskLifecycle"

    def get_steps(self) -> dex.StepList[TaskLifecycleRequest]:
        """Register the create, update, and delete Steps."""
        return dex.StepList.start_step(self.start).other_steps(
            self.create, self.created, self.update, self.updated, self.delete, self.deleted
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the request used to rename the Task after creation."""
        return dex.PersistenceSchema.of(_REQUEST)
