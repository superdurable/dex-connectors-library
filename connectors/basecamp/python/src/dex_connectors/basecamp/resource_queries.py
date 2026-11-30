# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bind Basecamp account resource reads to the generated Query contracts."""

import re
from collections.abc import Callable
from typing import Generic, TypeVar

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from . import _resources, models
from ._generated import definitions
from ._resource_json import resource_records
from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


class _ResourceQuery(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        path: Callable[[_Input], tuple[str, str]],
        invalid_ids: str,
        empty: Callable[[], _Output],
        decode: Callable[[bytes, str], _Output],
    ) -> None:
        self._client = client
        self._definition = definition
        self._path = path
        self._invalid_ids = invalid_ids
        self._empty = empty
        self._decode = decode

    def definition(self) -> QueryDefinition:
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        operation = self._definition.operation.operation_id

        def branch(name: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
            return QueryAttempt.branch_result(
                name, self._empty(), Receipt(), Failure(kind, "basecamp", operation, message)
            )

        def retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
            return QueryAttempt.retry(Failure(kind, "basecamp", operation, message), delay)

        try:
            path, expected = self._path(input)
        except ValueError:
            return branch("defect", FailureKind.VALIDATION, self._invalid_ids)
        response = await self._client.get_account_resource(call, path)
        if response.error == "credential":
            return branch("defect", FailureKind.AUTHENTICATION, "Basecamp credentials are unavailable")
        if response.error in ("request", "refresh"):
            return retry(FailureKind.TRANSPORT, "Basecamp request failed")
        if response.status == 429:
            return retry(FailureKind.RATE_LIMIT, "Basecamp rate limited the request", response.retry_after)
        if response.status == 408 or response.status >= 500:
            return retry(
                FailureKind.AVAILABILITY, "Basecamp is temporarily unavailable", response.retry_after
            )
        if response.error == "too_large":
            return branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Basecamp response exceeded the configured limit",
            )
        if response.error:
            return retry(FailureKind.TRANSPORT, "Basecamp response was interrupted")
        if expected and response.status == 404:
            return branch("notFound", FailureKind.NOT_FOUND, "Basecamp resource does not exist")
        if response.status != 200:
            return branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Basecamp rejected HTTP {response.status}",
            )
        try:
            value = self._decode(response.body, expected)
        except (ValueError, RecursionError):
            return branch("invalidResponse", FailureKind.PROTOCOL, "Basecamp returned invalid resource JSON")
        return QueryAttempt.branch_result("found" if expected else "listed", value, Receipt())


def resource_id(value: str) -> str:
    """Validate a positive Basecamp resource ID of up to sixteen ASCII digits."""
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{0,15}", value):
        raise ValueError("invalid resource identifier")
    return value


def list_projects(client: Client) -> _ResourceQuery[models.ListProjectsInput, models.ProjectsPage]:
    """Bind the listProjects account resource Query."""
    return _ResourceQuery(
        client,
        definitions.LIST_PROJECTS_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/projects.json", ""),
        "accountId is invalid",
        models.ProjectsPage,
        lambda body, expected: models.ProjectsPage(
            tuple(_resources.project(row, "") for row in resource_records(body, "project", True))
        ),
    )


def get_project(client: Client) -> _ResourceQuery[models.GetProjectInput, models.Project]:
    """Bind the getProject account resource Query."""
    return _ResourceQuery(
        client,
        definitions.GET_PROJECT_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/projects/{resource_id(input.project_id)}.json", input.project_id),
        "accountId or projectId is invalid",
        models.Project,
        lambda body, expected: _resources.project(
            resource_records(body, "projectDetails", False)[0], expected
        ),
    )


def list_todos(client: Client) -> _ResourceQuery[models.ListTodosInput, models.TodosPage]:
    """Bind the listTodos account resource Query."""
    return _ResourceQuery(
        client,
        definitions.LIST_TODOS_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/todolists/{resource_id(input.todo_list_id)}/todos.json", ""),
        "accountId or todoListId is invalid",
        models.TodosPage,
        lambda body, expected: models.TodosPage(
            tuple(_resources.todo(row, "") for row in resource_records(body, "todo", True))
        ),
    )


def get_todo(client: Client) -> _ResourceQuery[models.GetTodoInput, models.Todo]:
    """Bind the getTodo account resource Query."""
    return _ResourceQuery(
        client,
        definitions.GET_TODO_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/todos/{resource_id(input.todo_id)}.json", input.todo_id),
        "accountId or todoId is invalid",
        models.Todo,
        lambda body, expected: _resources.todo(resource_records(body, "todoDetails", False)[0], expected),
    )


def list_people(client: Client) -> _ResourceQuery[models.ListPeopleInput, models.PeoplePage]:
    """Bind the listPeople account resource Query."""
    return _ResourceQuery(
        client,
        definitions.LIST_PEOPLE_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/people.json", ""),
        "account ID is invalid",
        models.PeoplePage,
        lambda body, expected: models.PeoplePage(
            tuple(_resources.person(row, "") for row in resource_records(body, "person", True))
        ),
    )


def list_project_people(client: Client) -> _ResourceQuery[models.ListProjectPeopleInput, models.PeoplePage]:
    """Bind the listProjectPeople account resource Query."""
    return _ResourceQuery(
        client,
        definitions.LIST_PROJECT_PEOPLE_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/projects/{resource_id(input.project_id)}/people.json", ""),
        "project IDs are invalid",
        models.PeoplePage,
        lambda body, expected: models.PeoplePage(
            tuple(_resources.person(row, "") for row in resource_records(body, "person", True))
        ),
    )


def get_person(client: Client) -> _ResourceQuery[models.GetPersonInput, models.Person]:
    """Bind the getPerson account resource Query."""
    return _ResourceQuery(
        client,
        definitions.GET_PERSON_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/people/{resource_id(input.person_id)}.json", input.person_id),
        "person IDs are invalid",
        models.Person,
        lambda body, expected: _resources.person(resource_records(body, "person", False)[0], expected),
    )


def list_todo_lists(client: Client) -> _ResourceQuery[models.ListTodoListsInput, models.TodoListsPage]:
    """Bind the listTodoLists account resource Query."""
    return _ResourceQuery(
        client,
        definitions.LIST_TODO_LISTS_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/todosets/{resource_id(input.todo_set_id)}/todolists.json", ""),
        "to-do set IDs are invalid",
        models.TodoListsPage,
        lambda body, expected: models.TodoListsPage(
            tuple(_resources.todo_list(row, "") for row in resource_records(body, "todoList", True))
        ),
    )


def get_todo_list(client: Client) -> _ResourceQuery[models.GetTodoListInput, models.TodoList]:
    """Bind the getTodoList account resource Query."""
    return _ResourceQuery(
        client,
        definitions.GET_TODO_LIST_DEFINITION,
        lambda input: (
            f"/{resource_id(input.account_id)}/todolists/{resource_id(input.todo_list_id)}.json",
            input.todo_list_id,
        ),
        "to-do list IDs are invalid",
        models.TodoList,
        lambda body, expected: _resources.todo_list(resource_records(body, "todoList", False)[0], expected),
    )


def list_messages(client: Client) -> _ResourceQuery[models.ListMessagesInput, models.MessagesPage]:
    """Bind the listMessages account resource Query."""
    return _ResourceQuery(
        client,
        definitions.LIST_MESSAGES_DEFINITION,
        lambda input: (
            f"/{resource_id(input.account_id)}/message_boards/{resource_id(input.message_board_id)}/messages.json",
            "",
        ),
        "message board IDs are invalid",
        models.MessagesPage,
        lambda body, expected: models.MessagesPage(
            tuple(_resources.message(row, "") for row in resource_records(body, "message", True))
        ),
    )


def get_message(client: Client) -> _ResourceQuery[models.GetMessageInput, models.Message]:
    """Bind the getMessage account resource Query."""
    return _ResourceQuery(
        client,
        definitions.GET_MESSAGE_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/messages/{resource_id(input.message_id)}.json", input.message_id),
        "message IDs are invalid",
        models.Message,
        lambda body, expected: _resources.message(resource_records(body, "message", False)[0], expected),
    )


def list_schedule_entries(
    client: Client,
) -> _ResourceQuery[models.ListScheduleEntriesInput, models.ScheduleEntriesPage]:
    """Bind the listScheduleEntries account resource Query."""
    return _ResourceQuery(
        client,
        definitions.LIST_SCHEDULE_ENTRIES_DEFINITION,
        lambda input: (f"/{resource_id(input.account_id)}/schedules/{resource_id(input.schedule_id)}/entries.json", ""),
        "calendar IDs are invalid",
        models.ScheduleEntriesPage,
        lambda body, expected: models.ScheduleEntriesPage(
            tuple(_resources.schedule_entry(row, "") for row in resource_records(body, "scheduleEntry", True))
        ),
    )


def get_schedule_entry(client: Client) -> _ResourceQuery[models.GetScheduleEntryInput, models.ScheduleEntry]:
    """Bind the getScheduleEntry account resource Query."""
    return _ResourceQuery(
        client,
        definitions.GET_SCHEDULE_ENTRY_DEFINITION,
        lambda input: (
            f"/{resource_id(input.account_id)}/schedule_entries/{resource_id(input.entry_id)}.json",
            input.entry_id,
        ),
        "entry IDs are invalid",
        models.ScheduleEntry,
        lambda body, expected: _resources.schedule_entry(
            resource_records(body, "scheduleEntry", False)[0], expected
        ),
    )
