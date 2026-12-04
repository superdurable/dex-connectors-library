# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Apply absolute Basecamp resource changes and classify their acknowledgements."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from typing import Generic, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)

from . import models
from ._generated import definitions
from ._resources import resource_id
from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")

_REFUSALS = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_EMPTY = {None, "null", "[]", "{}"}


def _invalid_constant(token: str) -> None:
    raise ValueError("invalid JSON number")


def _raw_fields(body: bytes) -> dict[str, str]:
    # Go tests bounds and refusal evidence using the raw JSON bytes of each member.
    source = body.decode("utf-8", errors="replace").strip(" \r\n\t")
    if not source.startswith("{") or not source.endswith("}"):
        raise ValueError
    decoder = json.JSONDecoder(parse_int=str, parse_float=str, parse_constant=_invalid_constant)
    fields: dict[str, str] = {}
    index = _skip_space(source, 1)
    if index == len(source) - 1:
        return fields
    while index < len(source):
        if source[index] != '"':
            raise ValueError
        key, index = decoder.raw_decode(source, index)
        index = _skip_space(source, index)
        if source[index : index + 1] != ":":
            raise ValueError
        start = _skip_space(source, index + 1)
        _, end = decoder.raw_decode(source, start)
        fields[key] = source[start:end]
        index = _skip_space(source, end)
        if index == len(source) - 1:
            return fields
        if source[index : index + 1] != ",":
            raise ValueError
        index = _skip_space(source, index + 1)
    raise ValueError


def _skip_space(source: str, index: int) -> int:
    while index < len(source) and source[index] in " \r\n\t":
        index += 1
    return index


def _definite_refusal(status: int, fields: dict[str, str]) -> bool:
    if status not in _REFUSALS or fields.get("success") == "true":
        return False
    if any(fields.get(key) not in _EMPTY for key in ("data", "result", "results")):
        return False
    return any(
        fields.get(key) not in _EMPTY and fields.get(key) != '""'
        for key in ("code", "message", "error", "errors", "errorInfo")
    )


class _ResourceAction(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: MutationDefinition,
        method: str,
        request: Callable[[_Input], tuple[str, Mapping[str, object] | None, _Output]],
        empty: Callable[[], _Output],
        branch: str,
        *,
        success_status: int = 204,
        decode: Callable[[_Input, bytes], _Output] | None = None,
    ) -> None:
        self._client = client
        self._definition = definition
        self._method = method
        self._request = request
        self._empty = empty
        self._branch = branch
        self._success_status = success_status
        self._decode = decode

    def definition(self) -> MutationDefinition:
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: _Input) -> MutationAttempt[_Output]:
        operation = self._definition.operation.operation_id

        def failed(branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
            return MutationAttempt.branch_result(
                branch, self._empty(), Receipt(), Failure(kind, "basecamp", operation, message)
            )

        def retry(kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
            return MutationAttempt.retry(Failure(kind, "basecamp", operation, message), delay)

        try:
            path, body, result = self._request(input)
        except ValueError:
            return failed(
                "defect", FailureKind.VALIDATION, f"Invalid Basecamp input for {operation}"
            )
        response = await self._client.change_account_resource(call, self._method, path, body)
        repeated = call.context is not None and call.context.attempt > 1
        if response.error == "credential":
            if repeated:
                return retry(FailureKind.TRANSPORT, "An earlier Basecamp write remains unconfirmed")
            return failed("defect", FailureKind.AUTHENTICATION, "Basecamp credentials are unavailable")
        if response.error in ("refresh", "request"):
            return retry(FailureKind.TRANSPORT, "Basecamp request failed")
        if response.status == 429:
            return retry(FailureKind.RATE_LIMIT, "Basecamp rate limited the request", response.retry_after)
        if response.status == 408 or response.status >= 500:
            return retry(
                FailureKind.AVAILABILITY, "Basecamp is temporarily unavailable", response.retry_after
            )
        if response.error == "too_large":
            return retry(FailureKind.RESPONSE_TOO_LARGE, "Basecamp response exceeded the configured limit")
        if response.error:
            return retry(FailureKind.TRANSPORT, "Basecamp response was interrupted")
        if response.status != self._success_status:
            try:
                refusal = (
                    not repeated
                    and response.status in _REFUSALS
                    and _definite_refusal(response.status, _raw_fields(response.body))
                )
            except (ValueError, RecursionError):
                refusal = False
            if not refusal:
                return retry(FailureKind.TRANSPORT, "Basecamp write outcome is unknown")
            if response.status == 404:
                return failed("notFound", FailureKind.NOT_FOUND, "Basecamp resource does not exist")
            return failed("providerRejected", FailureKind.PROVIDER_REJECTION, "Basecamp rejected the write")
        if self._success_status == 204 and response.body:
            return retry(FailureKind.PROTOCOL, "Basecamp returned an unexpected write response body")
        if self._success_status == 200:
            try:
                fields = _raw_fields(response.body)
            except (ValueError, RecursionError):
                fields = {}
            if fields.get("success") == "false" or any(
                fields.get(key) not in _EMPTY for key in ("error", "errors")
            ):
                return retry(FailureKind.PROTOCOL, "Basecamp write response is contradictory")
            if self._decode is not None:
                try:
                    result = self._decode(input, response.body)
                except (ValueError, RecursionError, TypeError):
                    return retry(FailureKind.PROTOCOL, "Basecamp returned an invalid updated resource")
        return MutationAttempt.branch_result(self._branch, result, Receipt())


def _position(value: int) -> int:
    if type(value) is not int or not 1 <= value < 1 << 63:
        raise ValueError("invalid position")
    return value


def archive_project(client: Client) -> _ResourceAction[models.GetProjectInput, models.ProjectActionResult]:
    """Bind archiveProject to the configured Basecamp account API."""

    def request(
        value: models.GetProjectInput,
    ) -> tuple[str, dict[str, int] | None, models.ProjectActionResult]:
        path = (
            f"/{resource_id(value.account_id)}/projects/{resource_id(value.project_id)}/status/archived.json"
        )
        return path, None, models.ProjectActionResult(project_id=value.project_id, status="archived")

    return _ResourceAction(
        client, definitions.ARCHIVE_PROJECT_DEFINITION, "PUT", request, models.ProjectActionResult, "archived"
    )


def unarchive_project(client: Client) -> _ResourceAction[models.GetProjectInput, models.ProjectActionResult]:
    """Bind unarchiveProject to the configured Basecamp account API."""

    def request(
        value: models.GetProjectInput,
    ) -> tuple[str, dict[str, int] | None, models.ProjectActionResult]:
        path = f"/{resource_id(value.account_id)}/projects/{resource_id(value.project_id)}/status/active.json"
        return path, None, models.ProjectActionResult(project_id=value.project_id, status="active")

    return _ResourceAction(
        client, definitions.UNARCHIVE_PROJECT_DEFINITION, "PUT", request, models.ProjectActionResult, "active"
    )


def trash_project(client: Client) -> _ResourceAction[models.GetProjectInput, models.ProjectActionResult]:
    """Bind trashProject to the configured Basecamp account API."""

    def request(
        value: models.GetProjectInput,
    ) -> tuple[str, dict[str, int] | None, models.ProjectActionResult]:
        path = f"/{resource_id(value.account_id)}/projects/{resource_id(value.project_id)}.json"
        return path, None, models.ProjectActionResult(project_id=value.project_id, status="trashed")

    return _ResourceAction(
        client, definitions.TRASH_PROJECT_DEFINITION, "DELETE", request, models.ProjectActionResult, "trashed"
    )


def pin_message(client: Client) -> _ResourceAction[models.GetMessageInput, models.MessageActionResult]:
    """Bind pinMessage to the configured Basecamp account API."""

    def request(
        value: models.GetMessageInput,
    ) -> tuple[str, dict[str, int] | None, models.MessageActionResult]:
        path = f"/{resource_id(value.account_id)}/recordings/{resource_id(value.message_id)}/pin.json"
        return path, None, models.MessageActionResult(message_id=value.message_id, status="pinned")

    return _ResourceAction(
        client, definitions.PIN_MESSAGE_DEFINITION, "POST", request, models.MessageActionResult, "pinned"
    )


def unpin_message(client: Client) -> _ResourceAction[models.GetMessageInput, models.MessageActionResult]:
    """Bind unpinMessage to the configured Basecamp account API."""

    def request(
        value: models.GetMessageInput,
    ) -> tuple[str, dict[str, int] | None, models.MessageActionResult]:
        path = f"/{resource_id(value.account_id)}/recordings/{resource_id(value.message_id)}/pin.json"
        return path, None, models.MessageActionResult(message_id=value.message_id, status="unpinned")

    return _ResourceAction(
        client,
        definitions.UNPIN_MESSAGE_DEFINITION,
        "DELETE",
        request,
        models.MessageActionResult,
        "unpinned",
    )


def trash_message(client: Client) -> _ResourceAction[models.GetMessageInput, models.MessageActionResult]:
    """Bind trashMessage to the configured Basecamp account API."""

    def request(
        value: models.GetMessageInput,
    ) -> tuple[str, dict[str, int] | None, models.MessageActionResult]:
        path = (
            f"/{resource_id(value.account_id)}/recordings/{resource_id(value.message_id)}/status/trashed.json"
        )
        return path, None, models.MessageActionResult(message_id=value.message_id, status="trashed")

    return _ResourceAction(
        client, definitions.TRASH_MESSAGE_DEFINITION, "PUT", request, models.MessageActionResult, "trashed"
    )


def complete_todo(client: Client) -> _ResourceAction[models.GetTodoInput, models.TodoActionResult]:
    """Bind completeTodo to the configured Basecamp account API."""

    def request(value: models.GetTodoInput) -> tuple[str, dict[str, int] | None, models.TodoActionResult]:
        path = f"/{resource_id(value.account_id)}/todos/{resource_id(value.todo_id)}/completion.json"
        return path, None, models.TodoActionResult(todo_id=value.todo_id, status="completed")

    return _ResourceAction(
        client, definitions.COMPLETE_TODO_DEFINITION, "POST", request, models.TodoActionResult, "completed"
    )


def uncomplete_todo(client: Client) -> _ResourceAction[models.GetTodoInput, models.TodoActionResult]:
    """Bind uncompleteTodo to the configured Basecamp account API."""

    def request(value: models.GetTodoInput) -> tuple[str, dict[str, int] | None, models.TodoActionResult]:
        path = f"/{resource_id(value.account_id)}/todos/{resource_id(value.todo_id)}/completion.json"
        return path, None, models.TodoActionResult(todo_id=value.todo_id, status="active")

    return _ResourceAction(
        client, definitions.UNCOMPLETE_TODO_DEFINITION, "DELETE", request, models.TodoActionResult, "active"
    )


def trash_todo(client: Client) -> _ResourceAction[models.GetTodoInput, models.TodoActionResult]:
    """Bind trashTodo to the configured Basecamp account API."""

    def request(value: models.GetTodoInput) -> tuple[str, dict[str, int] | None, models.TodoActionResult]:
        path = f"/{resource_id(value.account_id)}/recordings/{resource_id(value.todo_id)}/status/trashed.json"
        return path, None, models.TodoActionResult(todo_id=value.todo_id, status="trashed")

    return _ResourceAction(
        client, definitions.TRASH_TODO_DEFINITION, "PUT", request, models.TodoActionResult, "trashed"
    )


def trash_todo_list(client: Client) -> _ResourceAction[models.GetTodoListInput, models.TodoListActionResult]:
    """Bind trashTodoList to the configured Basecamp account API."""

    def request(
        value: models.GetTodoListInput,
    ) -> tuple[str, dict[str, int] | None, models.TodoListActionResult]:
        todo_list_id = resource_id(value.todo_list_id)
        path = f"/{resource_id(value.account_id)}/recordings/{todo_list_id}/status/trashed.json"
        return path, None, models.TodoListActionResult(todo_list_id=value.todo_list_id, status="trashed")

    return _ResourceAction(
        client, definitions.TRASH_TODO_LIST_DEFINITION, "PUT", request, models.TodoListActionResult, "trashed"
    )


def trash_schedule_entry(
    client: Client,
) -> _ResourceAction[models.GetScheduleEntryInput, models.ScheduleEntryActionResult]:
    """Bind trashScheduleEntry to the configured Basecamp account API."""

    def request(
        value: models.GetScheduleEntryInput,
    ) -> tuple[str, dict[str, int] | None, models.ScheduleEntryActionResult]:
        path = (
            f"/{resource_id(value.account_id)}/recordings/{resource_id(value.entry_id)}/status/trashed.json"
        )
        return path, None, models.ScheduleEntryActionResult(entry_id=value.entry_id, status="trashed")

    return _ResourceAction(
        client,
        definitions.TRASH_SCHEDULE_ENTRY_DEFINITION,
        "PUT",
        request,
        models.ScheduleEntryActionResult,
        "trashed",
    )


def reposition_todo(client: Client) -> _ResourceAction[models.RepositionTodoInput, models.TodoActionResult]:
    """Bind repositionTodo to the configured Basecamp account API."""

    def request(
        value: models.RepositionTodoInput,
    ) -> tuple[str, dict[str, int] | None, models.TodoActionResult]:
        path = f"/{resource_id(value.account_id)}/todos/{resource_id(value.todo_id)}/position.json"
        body = {"position": _position(value.position)}
        if value.parent_id:
            body["parent_id"] = int(resource_id(value.parent_id))
        return path, body, models.TodoActionResult(todo_id=value.todo_id, status="repositioned")

    return _ResourceAction(
        client,
        definitions.REPOSITION_TODO_DEFINITION,
        "PUT",
        request,
        models.TodoActionResult,
        "repositioned",
    )


def reposition_todo_list(
    client: Client,
) -> _ResourceAction[models.RepositionTodoListInput, models.TodoListActionResult]:
    """Bind repositionTodoList to the configured Basecamp account API."""

    def request(
        value: models.RepositionTodoListInput,
    ) -> tuple[str, dict[str, int] | None, models.TodoListActionResult]:
        todo_list_id = resource_id(value.todo_list_id)
        path = f"/{resource_id(value.account_id)}/todosets/todolists/{todo_list_id}/position.json"
        body = {"position": _position(value.position)}
        return path, body, models.TodoListActionResult(todo_list_id=value.todo_list_id, status="repositioned")

    return _ResourceAction(
        client,
        definitions.REPOSITION_TODO_LIST_DEFINITION,
        "PUT",
        request,
        models.TodoListActionResult,
        "repositioned",
    )
