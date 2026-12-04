# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one Basecamp account resource through its operation-specific Dex Step."""

from dataclasses import dataclass, field
from typing import Any

import dex
from dex_connectors.sdk import QueryResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


@dataclass(frozen=True, slots=True)
class ResourceRequest:
    """Select a read, its account, and the associated resource or parent ID."""

    operation: str
    account_id: str = field(metadata={"dex_json_name": "accountId"})
    resource_id: str = field(default="", metadata={"dex_json_name": "resourceId"})


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Select the Basecamp read and identify its account and resource."
class _SelectResource(dex.Step[ResourceRequest]):
    def get_step_type(self) -> str:
        return "SelectResource"

    def execute(self, context: dex.Context, input: ResourceRequest) -> dex.StepDecision:
        match input.operation:
            case "listProjects":
                return dex.go_to(dex.StepRef("ListProjects"), basecamp.ListProjectsInput(input.account_id))
            case "getProject":
                return dex.go_to(
                    dex.StepRef("GetProject"), basecamp.GetProjectInput(input.account_id, input.resource_id)
                )
            case "listTodos":
                return dex.go_to(
                    dex.StepRef("ListTodos"), basecamp.ListTodosInput(input.account_id, input.resource_id)
                )
            case "getTodo":
                return dex.go_to(
                    dex.StepRef("GetTodo"), basecamp.GetTodoInput(input.account_id, input.resource_id)
                )
            case "listPeople":
                return dex.go_to(dex.StepRef("ListPeople"), basecamp.ListPeopleInput(input.account_id))
            case "listProjectPeople":
                return dex.go_to(
                    dex.StepRef("ListProjectPeople"),
                    basecamp.ListProjectPeopleInput(input.account_id, input.resource_id),
                )
            case "getPerson":
                return dex.go_to(
                    dex.StepRef("GetPerson"), basecamp.GetPersonInput(input.account_id, input.resource_id)
                )
            case "listTodoLists":
                return dex.go_to(
                    dex.StepRef("ListTodoLists"),
                    basecamp.ListTodoListsInput(input.account_id, input.resource_id),
                )
            case "getTodoList":
                return dex.go_to(
                    dex.StepRef("GetTodoList"), basecamp.GetTodoListInput(input.account_id, input.resource_id)
                )
            case "listMessages":
                return dex.go_to(
                    dex.StepRef("ListMessages"),
                    basecamp.ListMessagesInput(input.account_id, input.resource_id),
                )
            case "getMessage":
                return dex.go_to(
                    dex.StepRef("GetMessage"), basecamp.GetMessageInput(input.account_id, input.resource_id)
                )
            case "listScheduleEntries":
                return dex.go_to(
                    dex.StepRef("ListScheduleEntries"),
                    basecamp.ListScheduleEntriesInput(input.account_id, input.resource_id),
                )
            case "getScheduleEntry":
                return dex.go_to(
                    dex.StepRef("GetScheduleEntry"),
                    basecamp.GetScheduleEntryInput(input.account_id, input.resource_id),
                )
            case _:
                return dex.force_fail("Unknown Basecamp resource query")


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the selected Basecamp record or page."
class _ReturnResource(dex.Step[QueryResult[Any]]):
    def get_step_type(self) -> str:
        return "ReturnResource"

    def execute(self, context: dex.Context, input: QueryResult[Any]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ResourceFlow(dex.Flow[ResourceRequest]):
    """Run one account resource query on the saved Basecamp connection."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.start = _SelectResource()
        self.complete = _ReturnResource()
        self.list_projects = basecamp.new_list_projects_step(
            step_type="ListProjects",
            step_input_type=basecamp.ListProjectsInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested page of projects.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )
        self.get_project = basecamp.new_get_project_step(
            step_type="GetProject",
            step_input_type=basecamp.GetProjectInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
        )
        self.list_todos = basecamp.new_list_todos_step(
            step_type="ListTodos",
            step_input_type=basecamp.ListTodosInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested page of todos.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )
        self.get_todo = basecamp.new_get_todo_step(
            step_type="GetTodo",
            step_input_type=basecamp.GetTodoInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested todo.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
        )
        self.list_people = basecamp.new_list_people_step(
            step_type="ListPeople",
            step_input_type=basecamp.ListPeopleInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested page of people.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )
        self.list_project_people = basecamp.new_list_project_people_step(
            step_type="ListProjectPeople",
            step_input_type=basecamp.ListProjectPeopleInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested page of people.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )
        self.get_person = basecamp.new_get_person_step(
            step_type="GetPerson",
            step_input_type=basecamp.GetPersonInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested person.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
        )
        self.list_todo_lists = basecamp.new_list_todo_lists_step(
            step_type="ListTodoLists",
            step_input_type=basecamp.ListTodoListsInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested page of todo lists.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )
        self.get_todo_list = basecamp.new_get_todo_list_step(
            step_type="GetTodoList",
            step_input_type=basecamp.GetTodoListInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested todo list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
        )
        self.list_messages = basecamp.new_list_messages_step(
            step_type="ListMessages",
            step_input_type=basecamp.ListMessagesInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested page of messages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )
        self.get_message = basecamp.new_get_message_step(
            step_type="GetMessage",
            step_input_type=basecamp.GetMessageInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested message.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
        )
        self.list_schedule_entries = basecamp.new_list_schedule_entries_step(
            step_type="ListScheduleEntries",
            step_input_type=basecamp.ListScheduleEntriesInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested page of schedule entries.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.complete,
        )
        self.get_schedule_entry = basecamp.new_get_schedule_entry_step(
            step_type="GetScheduleEntry",
            step_input_type=basecamp.GetScheduleEntryInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Read the requested schedule entry.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampResourceReadPython"

    def get_steps(self) -> dex.StepList[ResourceRequest]:
        return dex.StepList.start_step(self.start).other_steps(
            self.list_projects,
            self.get_project,
            self.list_todos,
            self.get_todo,
            self.list_people,
            self.list_project_people,
            self.get_person,
            self.list_todo_lists,
            self.get_todo_list,
            self.list_messages,
            self.get_message,
            self.list_schedule_entries,
            self.get_schedule_entry,
            self.complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
