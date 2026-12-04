# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first task for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    Connection,
    GetTaskInput,
    ListTasksInput,
    Task,
    TaskPage,
    new_get_task_step,
    new_list_tasks_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class TaskPageSelection:
    """Select a lead and the offset and size of its task page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class TaskInspection:
    """The selected task, or an empty result when the page has no rows."""

    record: Task | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[TaskPageSelection]):
    def get_step_type(self) -> str:
        return "StartTaskPage"

    def execute(self, context: dex.Context, input: TaskPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListTasks"),
            ListTasksInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit),
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectTask(dex.Step[QueryResult[TaskPage]]):
    def get_step_type(self) -> str:
        return "SelectTask"

    def execute(self, context: dex.Context, input: QueryResult[TaskPage]) -> dex.StepDecision:
        if not input.value.tasks:
            return dex.graceful_complete(TaskInspection())
        return dex.go_to(dex.StepRef("GetTask"), GetTaskInput(task_id=input.value.tasks[0].id))


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnTask(dex.Step[QueryResult[Task]]):
    def get_step_type(self) -> str:
        return "ReturnTask"

    def execute(self, context: dex.Context, input: QueryResult[Task]) -> dex.StepDecision:
        return dex.graceful_complete(TaskInspection(input.value))


class TaskInspectionFlow(dex.Flow[TaskPageSelection]):
    """List tasks and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectTask()
        self.complete = _ReturnTask()
        self.page = new_list_tasks_step(
            step_type="ListTasks",
            step_input_type=ListTasksInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of tasks.",
            },
        )
        self.detail = new_get_task_step(
            step_type="GetTask",
            step_input_type=GetTaskInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected task by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseTaskInspectionPython"

    def get_steps(self) -> dex.StepList[TaskPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
