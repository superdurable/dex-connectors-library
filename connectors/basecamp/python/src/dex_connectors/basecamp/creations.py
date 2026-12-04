# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create Basecamp resources within the caller's persisted send budget."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from ipaddress import ip_address
from typing import Any, Generic, TypeVar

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
from dex_connectors.sdk.singledispatch import DecisionKind, Fence, Marker, WriteWindowTimeoutError

from . import _resources, models
from ._generated import definitions
from ._resource_json import resource_records
from ._resources import resource_id
from .client import Client, Exchange
from .resource_actions import _definite_refusal, _raw_fields
from .resource_changes import _schedule_fields, _todo_fields, _validate_text

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


def _has_valid_checkpoint(call: Call) -> bool:
    # Earlier Basecamp workers stored one marker directly instead of a per-call map.
    context = call.context
    if context is None or not context.has_last_heartbeat_value():
        return True
    try:
        checkpoint = context.get_last_heartbeat_value(dict[str, Any])
        if not isinstance(checkpoint, dict):
            return False
        if "singleDispatchMarkers" in checkpoint:
            entries = checkpoint["singleDispatchMarkers"]
            if not isinstance(entries, dict):
                return False
            if call.id not in entries:
                return True
            checkpoint = entries[call.id]
        return Marker.from_wire(checkpoint).call_id == call.id
    except Exception:
        return False


@dataclass(slots=True)
class _PendingCreation:
    client: Client
    call: Call
    path: str
    body: Mapping[str, object]
    retry_after: float = 0

    async def send(self, deadline: datetime) -> Exchange:
        return await self.client._send_request(
            self.call, "POST", self.client.api_base_url + self.path, self.body, self._receive_retry_after
        )

    def _receive_retry_after(self, delay: float) -> None:
        self.retry_after = delay


class _Creation(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: MutationDefinition,
        request: Callable[[_Input], tuple[str, Mapping[str, object]]],
        decode: Callable[[_Input, bytes], _Output],
        empty: Callable[[], _Output],
        branch: str,
    ) -> None:
        self._client = client
        self._definition = definition
        self._request = request
        self._decode = decode
        self._empty = empty
        self._branch = branch

    def definition(self) -> MutationDefinition:
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: _Input) -> MutationAttempt[_Output]:
        operation = self._definition.operation.operation_id

        def failure(kind: FailureKind, message: str) -> Failure:
            return Failure(kind, "basecamp", operation, message)

        try:
            path, body = self._request(input)
        except ValueError:
            return MutationAttempt.branch_result(
                "defect",
                self._empty(),
                Receipt(),
                failure(FailureKind.VALIDATION, "Invalid Basecamp creation input"),
            )
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return MutationAttempt.branch_result(
                "defect",
                self._empty(),
                Receipt(),
                failure(FailureKind.LOCAL_DEFECT, "Basecamp dispatch checkpoint is unavailable"),
            )
        if not _has_valid_checkpoint(call):
            return MutationAttempt.retry(
                failure(FailureKind.TRANSPORT, "Basecamp dispatch checkpoint could not be trusted")
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                failure(FailureKind.TRANSPORT, "Basecamp dispatch checkpoint could not be trusted")
            )
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(
                self._empty(),
                failure(FailureKind.TRANSPORT, "Basecamp creation could not be confirmed"),
                Receipt(),
            )

        pending = _PendingCreation(self._client, call, path, body)
        try:
            response = await fence.dispatch(pending.send)
        except WriteWindowTimeoutError as error:
            response = Exchange(
                status=error.observed_status or 0, retry_after=pending.retry_after, error="request"
            )
        except Exception:
            return MutationAttempt.retry(failure(FailureKind.AVAILABILITY, "Basecamp dispatch was deferred"))
        if response.status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return MutationAttempt.retry(
                    failure(FailureKind.AVAILABILITY, "Basecamp resend checkpoint is unavailable")
                )
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return MutationAttempt.retry(
                failure(kind, "Basecamp temporarily rejected creation"), response.retry_after
            )
        if response.error == "credential":
            if decision.prior_send_upper_bound:
                return MutationAttempt.retry(
                    failure(FailureKind.TRANSPORT, "An earlier Basecamp write remains unconfirmed")
                )
            return MutationAttempt.branch_result(
                "defect",
                self._empty(),
                Receipt(),
                failure(FailureKind.AUTHENTICATION, "Basecamp credentials are unavailable"),
            )
        if response.error or response.status == 408 or response.status >= 500:
            return MutationAttempt.retry(
                failure(FailureKind.TRANSPORT, "Basecamp creation outcome is unknown"), response.retry_after
            )
        if response.status != 201:
            try:
                refused = _definite_refusal(response.status, _raw_fields(response.body))
            except (ValueError, RecursionError):
                refused = False
            if refused and not decision.prior_send_upper_bound:
                try:
                    await fence.record_can_resend()
                except Exception:
                    return MutationAttempt.retry(
                        failure(FailureKind.TRANSPORT, "Basecamp rejection checkpoint is unavailable")
                    )
                return MutationAttempt.branch_result(
                    "providerRejected",
                    self._empty(),
                    Receipt(),
                    failure(FailureKind.PROVIDER_REJECTION, "Basecamp rejected creation"),
                )
            return MutationAttempt.retry(
                failure(FailureKind.TRANSPORT, "Basecamp creation outcome is unknown")
            )
        try:
            result = self._decode(input, response.body)
        except (ValueError, TypeError, RecursionError):
            return MutationAttempt.retry(
                failure(FailureKind.PROTOCOL, "Basecamp returned an invalid creation acknowledgement")
            )
        return MutationAttempt.branch_result(self._branch, result, Receipt())


def _valid_atom(value: str) -> bool:
    specials = set('()<>[]:;@,\\"')
    return (
        bool(value)
        and not value.startswith(".")
        and not value.endswith(".")
        and ".." not in value
        and all((ord(ch) >= 128 or 33 <= ord(ch) <= 126) and ch not in specials for ch in value)
    )


def _valid_address(value: str) -> bool:
    local, sep, domain = value.partition("@")
    if not sep or not _valid_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        try:
            ip_address(domain[1:-1])
        except ValueError:
            return False
        return "%" not in domain
    return _valid_atom(domain)


def create_project(client: Client) -> _Creation[models.CreateProjectInput, models.Project]:
    """Bind createProject with a persisted dispatch checkpoint."""

    def request(value: models.CreateProjectInput) -> tuple[str, Mapping[str, object]]:
        account = resource_id(value.account_id)
        _validate_text(value.name, value.description, 10000)
        return f"/{account}/projects.json", {
            "name": value.name,
            **({"description": value.description} if value.description else {}),
        }

    def decode(value: models.CreateProjectInput, body: bytes) -> models.Project:
        result = _resources.project(resource_records(body, "projectDetails", False)[0], "")
        if result.name != value.name:
            raise ValueError("Basecamp did not confirm resource creation")
        return result

    return _Creation(
        client, definitions.CREATE_PROJECT_DEFINITION, request, decode, models.Project, "created"
    )


def create_todo_list(client: Client) -> _Creation[models.CreateTodoListInput, models.TodoList]:
    """Bind createTodoList with a persisted dispatch checkpoint."""

    def request(value: models.CreateTodoListInput) -> tuple[str, Mapping[str, object]]:
        account = resource_id(value.account_id)
        _validate_text(value.name, value.description, 10000)
        return f"/{account}/todosets/{resource_id(value.todo_set_id)}/todolists.json", {
            "name": value.name,
            **({"description": value.description} if value.description else {}),
        }

    def decode(value: models.CreateTodoListInput, body: bytes) -> models.TodoList:
        result = _resources.todo_list(resource_records(body, "todoList", False)[0], "")
        if result.name != value.name:
            raise ValueError("Basecamp did not confirm resource creation")
        return result

    return _Creation(
        client, definitions.CREATE_TODO_LIST_DEFINITION, request, decode, models.TodoList, "created"
    )


def create_todo(client: Client) -> _Creation[models.CreateTodoInput, models.Todo]:
    """Bind createTodo with a persisted dispatch checkpoint."""

    def request(value: models.CreateTodoInput) -> tuple[str, Mapping[str, object]]:
        account = resource_id(value.account_id)
        return f"/{account}/todolists/{resource_id(value.todo_list_id)}/todos.json", _todo_fields(value)

    def decode(value: models.CreateTodoInput, body: bytes) -> models.Todo:
        result = _resources.todo(resource_records(body, "todoDetails", False)[0], "")
        if result.content != value.content:
            raise ValueError("Basecamp did not confirm resource creation")
        return result

    return _Creation(client, definitions.CREATE_TODO_DEFINITION, request, decode, models.Todo, "created")


def create_message(client: Client) -> _Creation[models.CreateMessageInput, models.Message]:
    """Bind createMessage with a persisted dispatch checkpoint."""

    def request(value: models.CreateMessageInput) -> tuple[str, Mapping[str, object]]:
        account = resource_id(value.account_id)
        _validate_text(value.subject, value.content, 100000)
        body: dict[str, object] = {
            "subject": value.subject,
            "status": "active" if value.publish else "drafted",
        }
        if value.content:
            body["content"] = value.content
        if value.subscriber_ids is not None:
            body["subscriptions"] = [int(resource_id(person)) for person in value.subscriber_ids]
        return f"/{account}/message_boards/{resource_id(value.message_board_id)}/messages.json", body

    def decode(value: models.CreateMessageInput, body: bytes) -> models.Message:
        result = _resources.message(resource_records(body, "message", False)[0], "")
        if result.subject != value.subject or result.status != ("active" if value.publish else "drafted"):
            raise ValueError("Basecamp did not confirm resource creation")
        return result

    return _Creation(
        client, definitions.CREATE_MESSAGE_DEFINITION, request, decode, models.Message, "created"
    )


def create_schedule_entry(client: Client) -> _Creation[models.CreateScheduleEntryInput, models.ScheduleEntry]:
    """Bind createScheduleEntry with a persisted dispatch checkpoint."""

    def request(value: models.CreateScheduleEntryInput) -> tuple[str, Mapping[str, object]]:
        account = resource_id(value.account_id)
        path = f"/{account}/schedules/{resource_id(value.schedule_id)}/entries.json"
        return path, _schedule_fields(value, "drafted" if value.draft else "active")

    def decode(value: models.CreateScheduleEntryInput, body: bytes) -> models.ScheduleEntry:
        result = _resources.schedule_entry(resource_records(body, "scheduleEntry", False)[0], "")
        if result.summary != value.summary:
            raise ValueError("Basecamp did not confirm resource creation")
        return result

    return _Creation(
        client, definitions.CREATE_SCHEDULE_ENTRY_DEFINITION, request, decode, models.ScheduleEntry, "created"
    )


def enroll_person(client: Client) -> _Creation[models.EnrollPersonInput, models.EnrollmentResult]:
    """Bind enrollPerson with a persisted dispatch checkpoint."""

    def request(value: models.EnrollPersonInput) -> tuple[str, Mapping[str, object]]:
        account = resource_id(value.account_id)
        _validate_text(value.name, "", 0)
        if not _valid_address(value.email_address):
            raise ValueError("invalid email address")
        body: dict[str, object] = {"people": [{"name": value.name, "email_address": value.email_address}]}
        if value.project_ids:
            body["project_ids"] = [int(resource_id(project)) for project in value.project_ids]
        if value.notify is not None:
            body["notify"] = value.notify
        return f"/{account}/account/enrollments/people.json", body

    def decode(value: models.EnrollPersonInput, body: bytes) -> models.EnrollmentResult:
        rows = resource_records(body, "enrollment", True)
        if (
            len(rows) != 1
            or rows[0].get("name") != value.name
            or rows[0].get("status") not in ("created", "existing")
        ):
            raise ValueError("invalid enrollment acknowledgement")
        return models.EnrollmentResult(_resources.person(rows[0], ""), rows[0]["status"])

    return _Creation(
        client, definitions.ENROLL_PERSON_DEFINITION, request, decode, models.EnrollmentResult, "enrolled"
    )
