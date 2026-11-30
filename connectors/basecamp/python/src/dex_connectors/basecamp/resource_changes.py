# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Apply and verify Basecamp resource replacements and project membership changes."""

from collections.abc import Mapping

from . import _resources, models
from ._generated import definitions
from ._resource_json import resource_records
from ._resources import resource_id
from .client import Client
from .resource_actions import _ResourceAction


def _validate_text(title: str, detail: str, detail_limit: int) -> None:
    if not title.strip(_resources._SPACE) or len(title.encode()) > 512 or len(detail.encode()) > detail_limit:
        raise ValueError("invalid Basecamp replacement text")


def update_project(client: Client) -> _ResourceAction[models.UpdateProjectInput, models.Project]:
    """Bind updateProject to the configured Basecamp account API."""

    def request(value: models.UpdateProjectInput) -> tuple[str, Mapping[str, object], models.Project]:
        _validate_text(value.name, value.description, 10000)
        path = f"/{resource_id(value.account_id)}/projects/{resource_id(value.project_id)}.json"
        return path, {"name": value.name, "description": value.description}, models.Project()

    def decode(value: models.UpdateProjectInput, body: bytes) -> models.Project:
        row = resource_records(body, "projectDetails", False)[0]
        result = _resources.project(row, value.project_id)
        if result.name != value.name:
            raise ValueError("Basecamp did not confirm the replacement")
        return result

    return _ResourceAction(
        client,
        definitions.UPDATE_PROJECT_DEFINITION,
        "PUT",
        request,
        models.Project,
        "updated",
        success_status=200,
        decode=decode,
    )


def update_todo_list(client: Client) -> _ResourceAction[models.UpdateTodoListInput, models.TodoList]:
    """Bind updateTodoList to the configured Basecamp account API."""

    def request(value: models.UpdateTodoListInput) -> tuple[str, Mapping[str, object], models.TodoList]:
        _validate_text(value.name, value.description, 10000)
        path = f"/{resource_id(value.account_id)}/todolists/{resource_id(value.todo_list_id)}.json"
        return (
            path,
            {"name": value.name, **({"description": value.description} if value.description else {})},
            models.TodoList(),
        )

    def decode(value: models.UpdateTodoListInput, body: bytes) -> models.TodoList:
        row = resource_records(body, "todoList", False)[0]
        result = _resources.todo_list(row, value.todo_list_id)
        if result.name != value.name:
            raise ValueError("Basecamp did not confirm the replacement")
        return result

    return _ResourceAction(
        client,
        definitions.UPDATE_TODO_LIST_DEFINITION,
        "PUT",
        request,
        models.TodoList,
        "updated",
        success_status=200,
        decode=decode,
    )


def update_message(client: Client) -> _ResourceAction[models.UpdateMessageInput, models.Message]:
    """Bind updateMessage to the configured Basecamp account API."""

    def request(value: models.UpdateMessageInput) -> tuple[str, Mapping[str, object], models.Message]:
        _validate_text(value.subject, value.content, 100000)
        path = f"/{resource_id(value.account_id)}/messages/{resource_id(value.message_id)}.json"
        return path, {"subject": value.subject, "content": value.content}, models.Message()

    def decode(value: models.UpdateMessageInput, body: bytes) -> models.Message:
        row = resource_records(body, "message", False)[0]
        result = _resources.message(row, value.message_id)
        if result.subject != value.subject:
            raise ValueError("Basecamp did not confirm the replacement")
        return result

    return _ResourceAction(
        client,
        definitions.UPDATE_MESSAGE_DEFINITION,
        "PUT",
        request,
        models.Message,
        "updated",
        success_status=200,
        decode=decode,
    )


def publish_message(client: Client) -> _ResourceAction[models.GetMessageInput, models.Message]:
    """Bind publishMessage to the configured Basecamp account API."""

    def request(value: models.GetMessageInput) -> tuple[str, Mapping[str, object], models.Message]:
        path = f"/{resource_id(value.account_id)}/messages/{resource_id(value.message_id)}.json"
        return path, {"status": "active"}, models.Message()

    def decode(value: models.GetMessageInput, body: bytes) -> models.Message:
        row = resource_records(body, "message", False)[0]
        result = _resources.message(row, value.message_id)
        if result.status != "active":
            raise ValueError("Basecamp did not confirm the replacement")
        return result

    return _ResourceAction(
        client,
        definitions.PUBLISH_MESSAGE_DEFINITION,
        "PUT",
        request,
        models.Message,
        "published",
        success_status=200,
        decode=decode,
    )


def grant_project_access(
    client: Client,
) -> _ResourceAction[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]:
    """Bind grantProjectAccess to the configured Basecamp account API."""

    def request(
        value: models.ProjectPersonAccessInput,
    ) -> tuple[str, Mapping[str, object], models.ProjectPersonAccessResult]:
        path = f"/{resource_id(value.account_id)}/projects/{resource_id(value.project_id)}/people/users.json"
        return (
            path,
            {"grant": [int(resource_id(value.person_id))]},
            models.ProjectPersonAccessResult(value.project_id, value.person_id, "granted"),
        )

    return _ResourceAction(
        client,
        definitions.GRANT_PROJECT_ACCESS_DEFINITION,
        "PUT",
        request,
        models.ProjectPersonAccessResult,
        "granted",
        success_status=200,
    )


def revoke_project_access(
    client: Client,
) -> _ResourceAction[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]:
    """Bind revokeProjectAccess to the configured Basecamp account API."""

    def request(
        value: models.ProjectPersonAccessInput,
    ) -> tuple[str, Mapping[str, object], models.ProjectPersonAccessResult]:
        path = f"/{resource_id(value.account_id)}/projects/{resource_id(value.project_id)}/people/users.json"
        return (
            path,
            {"revoke": [int(resource_id(value.person_id))]},
            models.ProjectPersonAccessResult(value.project_id, value.person_id, "revoked"),
        )

    return _ResourceAction(
        client,
        definitions.REVOKE_PROJECT_ACCESS_DEFINITION,
        "PUT",
        request,
        models.ProjectPersonAccessResult,
        "revoked",
        success_status=200,
    )


def update_todo(client: Client) -> _ResourceAction[models.UpdateTodoInput, models.Todo]:
    """Replace the complete editable to-do state, including both person lists."""

    def request(value: models.UpdateTodoInput) -> tuple[str, Mapping[str, object], models.Todo]:
        if value.assignee_ids is None or value.completion_subscriber_ids is None:
            raise ValueError("both person lists are required")
        path = f"/{resource_id(value.account_id)}/todos/{resource_id(value.todo_id)}.json"
        return path, _todo_fields(value), models.Todo()

    def decode(value: models.UpdateTodoInput, body: bytes) -> models.Todo:
        result = _resources.todo(resource_records(body, "todoDetails", False)[0], value.todo_id)
        if result.content != value.content:
            raise ValueError("Basecamp did not confirm the to-do content")
        return result

    return _ResourceAction(
        client,
        definitions.UPDATE_TODO_DEFINITION,
        "PUT",
        request,
        models.Todo,
        "updated",
        success_status=200,
        decode=decode,
    )


def update_schedule_entry(
    client: Client,
) -> _ResourceAction[models.UpdateScheduleEntryInput, models.ScheduleEntry]:
    """Replace a calendar entry, preserving participants unless a list was supplied."""

    def request(
        value: models.UpdateScheduleEntryInput,
    ) -> tuple[str, Mapping[str, object], models.ScheduleEntry]:
        if value.status not in ("active", "drafted"):
            raise ValueError("invalid schedule status")
        path = f"/{resource_id(value.account_id)}/schedule_entries/{resource_id(value.entry_id)}.json"
        return path, _schedule_fields(value, value.status), models.ScheduleEntry()

    def decode(value: models.UpdateScheduleEntryInput, body: bytes) -> models.ScheduleEntry:
        result = _resources.schedule_entry(resource_records(body, "scheduleEntry", False)[0], value.entry_id)
        if result.summary != value.summary:
            raise ValueError("Basecamp did not confirm the schedule summary")
        return result

    return _ResourceAction(
        client,
        definitions.UPDATE_SCHEDULE_ENTRY_DEFINITION,
        "PUT",
        request,
        models.ScheduleEntry,
        "updated",
        success_status=200,
        decode=decode,
    )


def _todo_fields(value: models.CreateTodoInput | models.UpdateTodoInput) -> dict[str, object]:
    _validate_text(value.content, value.description, 10000)
    body: dict[str, object] = {
        "content": value.content,
        "assignee_ids": [int(resource_id(person)) for person in value.assignee_ids or ()],
        "completion_subscriber_ids": [
            int(resource_id(person)) for person in value.completion_subscriber_ids or ()
        ],
    }
    if value.description:
        body["description"] = value.description
    for key, date in (("due_on", value.due_on), ("starts_on", value.starts_on)):
        if date:
            _resources.calendar_instant(date, True)
            body[key] = date
    return body


def _schedule_fields(
    value: models.CreateScheduleEntryInput | models.UpdateScheduleEntryInput, status: str
) -> dict[str, object]:
    _validate_text(value.summary, value.description, 100000)
    if _resources.calendar_instant(value.starts_at, value.all_day) > _resources.calendar_instant(
        value.ends_at, value.all_day
    ):
        raise ValueError("invalid schedule interval")
    body: dict[str, object] = {
        "summary": value.summary,
        "starts_at": value.starts_at,
        "ends_at": value.ends_at,
        "all_day": value.all_day,
        "status": status,
    }
    if value.description:
        body["description"] = value.description
    if value.participant_ids is not None:
        body["participant_ids"] = [int(resource_id(person)) for person in value.participant_ids]
    return body
