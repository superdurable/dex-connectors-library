# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Todoist API v1 HTTP client and Go-compatible operation attempts."""

import asyncio
import hashlib
import json
import re
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
from dex_connectors.sdk.providerhttp import (
    MAX_ERROR_BODY_BYTES,
    BodyTooLargeError,
    ProviderTransportError,
    RequestTrace,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    validate_base_url,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    Decision,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    CLOSE_TASK_DEFINITION,
    CREATE_TASK_DEFINITION,
    DELETE_TASK_DEFINITION,
    GET_TASK_DEFINITION,
    LIST_TASKS_DEFINITION,
    REOPEN_TASK_DEFINITION,
    UPDATE_TASK_CONTENT_DEFINITION,
)
from .models import (
    ClosedTask,
    CloseTaskInput,
    CreateTaskInput,
    DeleteTaskInput,
    DeleteTaskOutcome,
    GetTaskInput,
    ListTasksInput,
    ReopenedTask,
    ReopenTaskInput,
    Task,
    TaskPage,
    UpdateTaskInput,
)

_TASK_ID = re.compile(r"^[A-Za-z0-9_-]{1,128}$")
_CURSOR = re.compile(r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")
_REQUEST_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
_EXECUTE_TIMEOUT = timedelta(seconds=30)
DEFINITE_WRITE_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})
"""Statuses proving Todoist refused a write; any other status leaves its outcome unknown."""
_GO_WHITESPACE = (
    " \t\n\v\f\r\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007"
    "\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


class _RequestDispatchTrace(RequestTrace):
    def __init__(self) -> None:
        super().__init__()
        self.connection_started = False
        # A timeout after response headers keeps their status, so an accepted write is never resent.
        self.response_status = 0

    async def observe(self, event: str, info: dict[str, Any]) -> None:
        if event.endswith("connect_tcp.started") or event.endswith("connect_unix_socket.started"):
            self.connection_started = True
        await super().observe(event, info)

    @property
    def connect_timed_out_before_send(self) -> bool:
        return self.connection_started and not self.request_headers_started


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    body: bytes = b""
    failure: Failure | None = None
    retry_after: float = 0
    transient: bool = False
    undispatched: bool = False
    local_defect: bool = False


@dataclass(frozen=True, slots=True)
class _AttemptBudget:
    write_deadline: float
    attempt_deadline: float
    minimum_request_seconds: float


def _attempt_budget(call: Call) -> _AttemptBudget:
    available = 30.0
    if call.context is not None and call.context.deadline is not None:
        available = min(available, (call.context.deadline - datetime.now(UTC)).total_seconds())
    available = max(0.0, available)
    started = time.monotonic()
    return _AttemptBudget(started + available * 7 / 12, started + available * 5 / 6, available / 10)


def _is_terminal_credential_error(error: BaseException) -> bool:
    """Report a credential resolution failure that no retry fixes; every other error is transient."""
    # Imported here because the generated connection module imports this module.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "todoist", operation, message)


def _valid_task_id(value: object) -> bool:
    return isinstance(value, str) and _TASK_ID.fullmatch(value) is not None


def _valid_cursor(value: object) -> bool:
    return isinstance(value, str) and (
        not value or len(value) <= 4096 and _CURSOR.fullmatch(value) is not None
    )


def _valid_text(value: str) -> bool:
    try:
        value.encode("utf-8")
        return True
    except (UnicodeEncodeError, AttributeError):
        return False


def _decode_task(body: bytes) -> Task | None:
    try:
        data = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    if not _valid_task_id(data.get("id")) or not _valid_task_id(data.get("project_id")):
        return None
    if not isinstance(data.get("content"), str) or not isinstance(data.get("description"), str):
        return None
    if not isinstance(data.get("checked"), bool):
        return None
    return Task(data["id"], data["project_id"], data["content"], data["description"], data["checked"])


def _decode_page(body: bytes, input: ListTasksInput) -> TaskPage | None:
    try:
        data = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        return None
    if "next_cursor" not in data:
        return None
    cursor = data["next_cursor"]
    if cursor is None:
        cursor = ""
    if not _valid_cursor(cursor) or cursor and cursor == input.cursor:
        return None
    assert isinstance(cursor, str)
    raw_tasks = data["results"]
    if len(raw_tasks) > (input.limit or 50):
        return None
    tasks = []
    seen = set()
    for raw_task in raw_tasks:
        task = _decode_task(json.dumps(raw_task).encode())
        if task is None or task.id in seen or input.project_id and task.project_id != input.project_id:
            return None
        seen.add(task.id)
        tasks.append(task)
    return TaskPage(tuple(tasks), cursor)


class Client:
    """Resolve credentials per call and send redirect-safe provider requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Todoist configuration and credential source are required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Todoist timeout and response bound must be positive")
        self.base_url = validate_base_url(config.base_url or "https://api.todoist.com/api/v1")
        self.max_response_bytes = config.max_response_bytes or 1_048_576
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds or 15)

    def get_task(self) -> "GetTaskOperation":
        """Return the active-task Query."""
        return GetTaskOperation(self)

    def update_task_content(self) -> "UpdateTaskOperation":
        """Return the absolute-field replacement Mutation."""
        return UpdateTaskOperation(self)

    def list_tasks(self) -> "ListTasksOperation":
        """Return the one-page task Query."""
        return ListTasksOperation(self)

    def create_task(self) -> "CreateTaskOperation":
        """Return the task-creation Mutation."""
        return CreateTaskOperation(self)

    def delete_task(self) -> "DeleteTaskOperation":
        """Return the task-deletion Mutation."""
        return DeleteTaskOperation(self)

    def close_task(self) -> "CloseTaskOperation":
        """Close a task with Todoist command UUID deduplication."""
        return CloseTaskOperation(self)

    def reopen_task(self) -> "ReopenTaskOperation":
        """Restore the task to its active state."""
        return ReopenTaskOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider transport after Worker shutdown."""
        await self.http_client.aclose()

    async def _authorize(self, call: Call, operation: str) -> tuple[str | None, _Exchange | None]:
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if _is_terminal_credential_error(error):
                return None, _Exchange(
                    failure=_failure(
                        operation,
                        FailureKind.AUTHENTICATION,
                        "connection credentials are missing or need reauthorization",
                    ),
                    local_defect=True,
                )
            return None, _Exchange(
                failure=_failure(
                    operation,
                    FailureKind.AVAILABILITY,
                    "connection credentials could not be read, so the request was not sent",
                ),
                transient=True,
                undispatched=True,
            )
        token = credentials.api_token.reveal()
        if not is_header_safe_credential(token):
            return None, _Exchange(
                failure=_failure(operation, FailureKind.AUTHENTICATION, "connection credentials are invalid"),
                local_defect=True,
            )
        return token, None

    async def _send(
        self,
        operation: str,
        token: str,
        method: str,
        path: str,
        payload: dict[str, Any] | bytes | None = None,
        request_id: str = "",
        budget: _AttemptBudget | None = None,
        is_write: bool = False,
        trace: _RequestDispatchTrace | None = None,
    ) -> _Exchange:
        """Send one bounded request; ``trace`` keeps the response status for a caller's deadline."""
        if budget is None:
            return await self._send_raw(operation, token, method, path, payload, request_id, trace)
        deadline = budget.write_deadline if is_write else budget.attempt_deadline
        remaining = deadline - time.monotonic()
        if budget.minimum_request_seconds <= 0 or remaining < budget.minimum_request_seconds:
            return _Exchange(
                failure=_failure(
                    operation,
                    FailureKind.AVAILABILITY,
                    "too little attempt time remained, so the request was not sent",
                ),
                transient=True,
                undispatched=True,
            )
        if trace is None:
            trace = _RequestDispatchTrace()
        try:
            return await asyncio.wait_for(
                self._send_raw(operation, token, method, path, payload, request_id, trace), remaining
            )
        except TimeoutError:
            return _Exchange(
                status=trace.response_status,
                failure=_failure(
                    operation,
                    FailureKind.TRANSPORT,
                    (
                        "Todoist could not be reached, so the request was not sent"
                        if trace.connect_timed_out_before_send
                        else "Todoist request did not return a complete response"
                    ),
                ),
                transient=True,
                undispatched=trace.connect_timed_out_before_send,
            )

    async def _send_raw(
        self,
        operation: str,
        token: str,
        method: str,
        path: str,
        payload: dict[str, Any] | bytes | None = None,
        request_id: str = "",
        trace: _RequestDispatchTrace | None = None,
    ) -> _Exchange:
        headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
        if method == "POST":
            headers["Content-Type"] = (
                "application/x-www-form-urlencoded" if path == "/sync" else "application/json"
            )
        if request_id:
            headers["X-Request-ID"] = request_id
        content = (
            payload
            if isinstance(payload, bytes)
            else (
                json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
                if payload is not None
                else None
            )
        )
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, content=content, headers=headers
            )
        except (ValueError, httpx.HTTPError):
            return _Exchange(
                failure=_failure(operation, FailureKind.LOCAL_DEFECT, "Todoist request could not be built"),
                local_defect=True,
            )
        try:
            request_trace = trace if trace is not None else _RequestDispatchTrace()
            request.extensions["trace"] = request_trace.observe
            response = await self.http_client.send(request, follow_redirects=False, stream=True)
        except httpx.TransportError:
            was_undispatched = request_trace.provably_not_sent
            message = (
                "Todoist could not be reached, so the request was not sent"
                if was_undispatched
                else "Todoist request did not return a complete response"
            )
            return _Exchange(
                failure=_failure(operation, FailureKind.TRANSPORT, message),
                transient=True,
                undispatched=was_undispatched,
            )
        status = response.status_code
        request_trace.response_status = status
        if method == "DELETE" and 200 <= status < 300:
            await response.aclose()
            return _Exchange(status=status)
        if not 200 <= status < 300:
            error_body = b""
            if operation in ("closeTask", "reopenTask") and status in DEFINITE_WRITE_REFUSAL_STATUSES:
                try:
                    error_body = await read_bounded_body(response, MAX_ERROR_BODY_BYTES)
                except (ProviderTransportError, BodyTooLargeError):
                    pass  # An incomplete error body cannot prove the write was refused.
            else:
                await response.aclose()
            kind = FailureKind.PROVIDER_REJECTION
            if status == 401:
                kind = FailureKind.AUTHENTICATION
            elif status == 403:
                kind = FailureKind.AUTHORIZATION
            elif status == 404:
                kind = FailureKind.NOT_FOUND
            elif status == 409:
                kind = FailureKind.CONFLICT
            elif status in (400, 422):
                kind = FailureKind.VALIDATION
            elif status == 429:
                kind = FailureKind.RATE_LIMIT
            elif status == 408 or status >= 500:
                kind = FailureKind.AVAILABILITY
            retry_after = (
                parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                if status == 429 or status == 408 or status >= 500
                else 0
            )
            return _Exchange(
                status=status,
                body=error_body,
                failure=_failure(operation, kind, f"Todoist returned HTTP {status}"),
                retry_after=retry_after,
                transient=status == 408 or status >= 500,
            )
        try:
            body = await read_bounded_body(response, self.max_response_bytes)
        except BodyTooLargeError:
            return _Exchange(
                status=status,
                failure=_failure(
                    operation,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Todoist response was interrupted or exceeded the response limit",
                ),
            )
        except ProviderTransportError:
            return _Exchange(
                status=status,
                failure=_failure(
                    operation,
                    FailureKind.PROTOCOL,
                    "Todoist response was interrupted or exceeded the response limit",
                ),
                transient=True,
            )
        if token.encode() in body:
            return _Exchange(
                status=status,
                failure=_failure(
                    operation, FailureKind.PROTOCOL, "Todoist returned credential material in the response"
                ),
            )
        return _Exchange(status=status, body=body)

    async def _task_request(
        self,
        operation: str,
        token: str,
        method: str,
        task_id: str,
        payload: dict[str, Any] | None = None,
        budget: _AttemptBudget | None = None,
        is_write: bool = False,
    ) -> tuple[_Exchange, Task | None]:
        answer = await self._send(
            operation,
            token,
            method,
            "/tasks/" + task_id,
            payload,
            budget=budget,
            is_write=is_write,
        )
        if answer.failure is not None:
            return answer, None
        task = _decode_task(answer.body)
        if task is None or task.id != task_id:
            return _Exchange(
                status=answer.status,
                failure=_failure(
                    operation, FailureKind.PROTOCOL, "Todoist returned an invalid task response"
                ),
            ), None
        return answer, task


class GetTaskOperation:
    """Read one active task and classify provider outcomes."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return GET_TASK_DEFINITION

    async def invoke(self, call: Call, input: GetTaskInput) -> QueryAttempt[Task]:
        """Read one active task with retries for transient failures."""
        operation = "getTask"
        if not _valid_task_id(input.task_id):
            return QueryAttempt.branch_result(
                "defect",
                Task(),
                Receipt(),
                _failure(operation, FailureKind.VALIDATION, "taskId must be a non-empty opaque task ID"),
            )
        budget = _attempt_budget(call)
        token, rejected = await self.client._authorize(call, operation)
        if rejected is not None:
            answer, task = rejected, None
        else:
            assert token is not None
            answer, task = await self.client._task_request(
                operation, token, "GET", input.task_id, budget=budget
            )
        if answer.failure is None:
            return QueryAttempt.branch_result("found", task or Task(), Receipt())
        if answer.local_defect:
            branch = "defect"
        elif answer.transient or answer.status == 429:
            return QueryAttempt.retry(answer.failure, answer.retry_after)
        elif answer.status == 404:
            branch = "notFound"
        elif answer.failure.kind in (FailureKind.PROTOCOL, FailureKind.RESPONSE_TOO_LARGE):
            branch = "invalidResponse"
        else:
            branch = "providerRejected"
        return QueryAttempt.branch_result(branch, Task(), Receipt(), answer.failure)


class UpdateTaskOperation:
    """Replace selected fields and confirm an unusable answer by read-back."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return UPDATE_TASK_CONTENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateTaskInput) -> IdempotencyKey:
        """Preserve the Dex Call ID for absolute field replacement."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateTaskInput) -> MutationAttempt[Task]:
        """Patch fields and read back an unconfirmed success once."""
        operation = "updateTaskContent"
        if (
            not _valid_task_id(input.task_id)
            or input.content is None
            and input.description is None
            or input.content is not None
            and (not _valid_text(input.content) or not input.content.strip(_GO_WHITESPACE))
            or input.description is not None
            and not _valid_text(input.description)
        ):
            return MutationAttempt.branch_result(
                "defect",
                Task(),
                Receipt(),
                _failure(
                    operation,
                    FailureKind.VALIDATION,
                    "taskId and at least one valid field are required; "
                    "specified content must be non-blank UTF-8",
                ),
            )
        payload = {}
        if input.content is not None:
            payload["content"] = input.content
        if input.description is not None:
            payload["description"] = input.description
        if len(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()) > 1 << 20:
            return MutationAttempt.branch_result(
                "defect",
                Task(),
                Receipt(),
                _failure(
                    operation, FailureKind.VALIDATION, "encoded fields exceed Todoist's 1 MiB request limit"
                ),
            )
        budget = _attempt_budget(call)
        token, rejected = await self.client._authorize(call, operation)
        if rejected is not None:
            answer, task = rejected, None
        else:
            assert token is not None
            answer, task = await self.client._task_request(
                operation, token, "POST", input.task_id, payload, budget=budget, is_write=True
            )
        matches = (
            task is not None
            and (input.content is None or task.content == input.content)
            and (input.description is None or task.description == input.description)
        )
        if 200 <= answer.status < 300 and (answer.failure is not None or not matches):
            assert token is not None
            read, read_task = await self.client._task_request(
                operation, token, "GET", input.task_id, budget=budget
            )
            read_matches = (
                read_task is not None
                and (input.content is None or read_task.content == input.content)
                and (input.description is None or read_task.description == input.description)
            )
            if read.failure is None and read_matches:
                return MutationAttempt.branch_result("updated", read_task or Task(), Receipt())
            # An accepted update never selects a failure branch; the repeated replacement answers instead.
            if read.status == 404:
                return MutationAttempt.retry(
                    _failure(
                        operation,
                        FailureKind.NOT_FOUND,
                        "Todoist answered the update, but the task is no longer active; "
                        "the specified fields are unconfirmed, so the update repeats",
                    )
                )
            if read.status in DEFINITE_WRITE_REFUSAL_STATUSES:
                assert read.failure is not None
                return MutationAttempt.retry(
                    _failure(
                        operation,
                        read.failure.kind,
                        f"Todoist rejected the read-back with HTTP {read.status}, "
                        "so the update could not be confirmed; repeating it is safe "
                        "because it sets absolute field values",
                    )
                )
            return MutationAttempt.retry(
                read.failure
                or answer.failure
                or _failure(operation, FailureKind.PROTOCOL, "Todoist did not confirm the specified fields"),
                read.retry_after,
            )
        if answer.failure is None:
            return MutationAttempt.branch_result("updated", task or Task(), Receipt())
        if answer.local_defect:
            branch = "defect"
        elif answer.transient or answer.status == 429:
            return MutationAttempt.retry(answer.failure, answer.retry_after)
        elif answer.status == 404:
            branch = "notFound"
        elif answer.status in DEFINITE_WRITE_REFUSAL_STATUSES:
            branch = "providerRejected"
        else:
            # Repeating an absolute replacement is safe, so an unknown outcome retries.
            return MutationAttempt.retry(answer.failure, answer.retry_after)
        return MutationAttempt.branch_result(branch, Task(), Receipt(), answer.failure)


class ListTasksOperation:
    """Read and validate one bounded task page."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return LIST_TASKS_DEFINITION

    async def invoke(self, call: Call, input: ListTasksInput) -> QueryAttempt[TaskPage]:
        """Read one cursor page, preserving the caller's filters."""
        operation = "listTasks"
        if (
            input.project_id
            and not _valid_task_id(input.project_id)
            or type(input.limit) is not int
            or not 0 <= input.limit <= 200
            or not _valid_cursor(input.cursor)
        ):
            return QueryAttempt.branch_result(
                "defect",
                TaskPage(),
                Receipt(),
                _failure(operation, FailureKind.VALIDATION, "invalid projectId, cursor, or limit"),
            )
        query = {}
        if input.project_id:
            query["project_id"] = input.project_id
        if input.cursor:
            query["cursor"] = input.cursor
        if input.limit:
            query["limit"] = str(input.limit)
        path = "/tasks" + ("?" + urlencode(sorted(query.items())) if query else "")
        budget = _attempt_budget(call)
        token, rejected = await self.client._authorize(call, operation)
        if rejected is not None:
            answer = rejected
        else:
            assert token is not None
            answer = await self.client._send(operation, token, "GET", path, budget=budget)
        if answer.failure is not None:
            if answer.local_defect:
                branch = "defect"
            elif answer.transient or answer.status == 429:
                return QueryAttempt.retry(answer.failure, answer.retry_after)
            elif answer.failure.kind in (FailureKind.PROTOCOL, FailureKind.RESPONSE_TOO_LARGE):
                branch = "invalidResponse"
            else:
                branch = "providerRejected"
            return QueryAttempt.branch_result(branch, TaskPage(), Receipt(), answer.failure)
        page = _decode_page(answer.body, input)
        if page is None:
            return QueryAttempt.branch_result(
                "invalidResponse",
                TaskPage(),
                Receipt(),
                _failure(operation, FailureKind.PROTOCOL, "Todoist returned an invalid task page"),
            )
        return QueryAttempt.branch_result("listed", page, Receipt())


class _FencedCreate:
    """One createTask attempt behind the single-dispatch Fence; unknown outcomes resend until the cap."""

    def __init__(self, call: Call, fence: Fence, decision: Decision) -> None:
        self.fence, self.decision = fence, decision
        self.can_resend_unknown_outcome = decision.prior_send_upper_bound + 1 < call.max_sends
        self.has_possible_earlier_send = decision.prior_send_upper_bound > 0

    @classmethod
    async def start(cls, call: Call) -> "_FencedCreate | MutationAttempt[Task]":
        """Decide whether this attempt may send, or return the attempt that forbids it."""
        try:
            # The client's own 7/12 write deadline ends the POST first, so its dispatch evidence is kept.
            fence = Fence(call, _EXECUTE_TIMEOUT, write_window_fraction=2 / 3, max_sends=call.max_sends)
        except ValueError:
            return MutationAttempt.retry(
                _failure(
                    "createTask",
                    FailureKind.AVAILABILITY,
                    "Todoist dispatch checkpoint is unavailable, so nothing was sent in this attempt",
                )
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                _failure(
                    "createTask",
                    FailureKind.AVAILABILITY,
                    "Todoist dispatch checkpoint is unreadable, so nothing was sent in this attempt",
                )
            )
        has_accepted_task = decision.marker is not None and bool(decision.marker.provider_id)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED and not has_accepted_task:
            return MutationAttempt.uncertain(
                Task(),
                _failure(
                    "createTask",
                    FailureKind.TRANSPORT,
                    "earlier attempts of this Step may have created the task and the send cap "
                    "is reached, so it is not sent again",
                ),
                Receipt(),
            )
        return cls(call, fence, decision)

    def accepted_task_id(self) -> str:
        """Return the task ID an earlier attempt saved, or empty when none was accepted."""
        return self.decision.marker.provider_id if self.decision.marker is not None else ""

    async def credential_failure(self, rejected: _Exchange) -> MutationAttempt[Task]:
        """Map a credential failure before the send."""
        assert rejected.failure is not None
        # notSent after a possible earlier send would hide it, so only a first-send decision records it.
        if self.decision.kind == DecisionKind.SEND_ALLOWED and not self.has_possible_earlier_send:
            try:
                await self.fence.record_not_sent()
            except Exception:
                return MutationAttempt.retry(
                    _failure(
                        "createTask",
                        FailureKind.AVAILABILITY,
                        "Todoist credentials failed and the not-sent checkpoint could not be recorded",
                    )
                )
        if rejected.local_defect:
            return self.defect_or_select_uncertain(rejected.failure)
        return MutationAttempt.retry(rejected.failure, rejected.retry_after)

    async def dispatch(
        self, send: Callable[[datetime], Awaitable[_Exchange]], trace: _RequestDispatchTrace
    ) -> "_Exchange | MutationAttempt[Task]":
        """Send once behind the Fence, or return the attempt when the Fence forbids sending.

        ``trace`` is the send's request trace; its status decides a write window that ends mid-body.
        """
        try:
            return await self.fence.dispatch(send)
        except (CheckpointError, InsufficientAttemptTimeError):
            return MutationAttempt.retry(
                _failure(
                    "createTask",
                    FailureKind.AVAILABILITY,
                    "Todoist dispatch checkpoint or attempt time is unavailable, so the request was not sent",
                )
            )
        except DispatchNotAllowedError:
            return MutationAttempt.retry(
                _failure(
                    "createTask",
                    FailureKind.AVAILABILITY,
                    "Todoist dispatch was not allowed, so nothing was sent",
                )
            )
        except TimeoutError:
            if 200 <= trace.response_status < 300:
                # Todoist accepted the creation before the body arrived, so a resend could duplicate it.
                return MutationAttempt.uncertain(
                    Task(),
                    _failure(
                        "createTask",
                        FailureKind.TRANSPORT,
                        "Todoist accepted the creation but its response was cut off, "
                        "so the task is unconfirmed",
                    ),
                    Receipt(),
                )
            return self.resend_or_select_uncertain(
                _failure(
                    "createTask", FailureKind.TRANSPORT, "Todoist request did not return a complete response"
                )
            )

    async def attempt_for_unaccepted_create(self, answer: _Exchange) -> MutationAttempt[Task]:
        """Map a sent request without a usable task; an unknown outcome resends below the cap."""
        assert answer.failure is not None
        if 200 <= answer.status < 300:
            # Todoist accepted the creation, so a resend could create a second task.
            return MutationAttempt.uncertain(Task(), answer.failure, Receipt())
        if answer.local_defect:
            # The request was never built, so nothing was sent; a lost checkpoint only keeps the claim.
            try:
                await self.fence.record_can_resend()
            except Exception:
                pass
            return self.defect_or_select_uncertain(answer.failure)
        if answer.undispatched or answer.status in (429, 503):
            try:
                await self.fence.record_can_resend()
            except Exception:
                return MutationAttempt.retry(
                    _failure(
                        "createTask",
                        FailureKind.AVAILABILITY,
                        "Todoist retry checkpoint could not be recorded",
                    ),
                    answer.retry_after,
                )
            return MutationAttempt.retry(answer.failure, answer.retry_after)
        if answer.status in DEFINITE_WRITE_REFUSAL_STATUSES:
            return await self.reject_or_select_uncertain(answer.failure)
        return self.resend_or_select_uncertain(answer.failure, answer.retry_after)

    async def record_accepted_task(self, task_id: str) -> bool:
        """Save the accepted task ID so a replayed attempt reads it back instead of resending.

        Returns whether the ID was saved; a lost identity checkpoint only keeps the claim.
        """
        try:
            await self.fence.record_provider_id(task_id)
        except Exception:
            return False
        return True

    def resend_or_select_uncertain(self, cause: Failure, retry_after: float = 0) -> MutationAttempt[Task]:
        """Retry an unknown outcome while the send cap allows another send."""
        if self.can_resend_unknown_outcome:
            # The claim stays the last marker, so the next attempt counts this send.
            return MutationAttempt.retry(cause, retry_after)
        return MutationAttempt.uncertain(Task(), cause, Receipt())

    async def reject_or_select_uncertain(self, cause: Failure) -> MutationAttempt[Task]:
        """Select providerRejected only when no earlier send of this call may have written."""
        if self.has_possible_earlier_send:
            return MutationAttempt.uncertain(Task(), cause, Receipt())
        try:
            await self.fence.record_can_resend()
        except Exception:
            return MutationAttempt.retry(
                _failure(
                    "createTask",
                    FailureKind.AVAILABILITY,
                    "Todoist rejection checkpoint could not be recorded",
                )
            )
        return MutationAttempt.branch_result("providerRejected", Task(), Receipt(), cause)

    def defect_or_select_uncertain(self, cause: Failure) -> MutationAttempt[Task]:
        """Select defect only when no earlier send of this call may have written."""
        if self.has_possible_earlier_send:
            return MutationAttempt.uncertain(Task(), cause, Receipt())
        return MutationAttempt.branch_result("defect", Task(), Receipt(), cause)


class CreateTaskOperation:
    """Create one task with stable request identity and a bounded resend of unknown outcomes."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return CREATE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateTaskInput) -> IdempotencyKey:
        """Derive Todoist's UUID-shaped X-Request-ID from the Dex Call ID."""
        digest = bytearray(hashlib.sha256(("todoist/createTask/" + str(call_id)).encode()).digest())
        digest[6] = digest[6] & 0x0F | 0x50
        digest[8] = digest[8] & 0x3F | 0x80
        encoded = digest[:16].hex()
        return IdempotencyKey(
            f"{encoded[:8]}-{encoded[8:12]}-{encoded[12:16]}-{encoded[16:20]}-{encoded[20:]}"
        )

    async def invoke(self, call: Call, input: CreateTaskInput) -> MutationAttempt[Task]:
        """Create behind the Fence; resend an unknown outcome below the cap, never a known task ID."""
        operation = "createTask"
        if (
            not _valid_text(input.content)
            or not input.content.strip(_GO_WHITESPACE)
            or not _valid_text(input.description)
            or input.project_id
            and not _valid_task_id(input.project_id)
            or _REQUEST_ID.fullmatch(str(call.idempotency_key)) is None
        ):
            return MutationAttempt.branch_result(
                "defect",
                Task(),
                Receipt(),
                _failure(
                    operation,
                    FailureKind.VALIDATION,
                    "valid content, description, projectId, and stable request identity are required",
                ),
            )
        payload = {"content": input.content}
        if input.description:
            payload["description"] = input.description
        if input.project_id:
            payload["project_id"] = input.project_id
        if len(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()) > 1 << 20:
            return MutationAttempt.branch_result(
                "defect",
                Task(),
                Receipt(),
                _failure(
                    operation, FailureKind.VALIDATION, "encoded task exceeds Todoist's 1 MiB request limit"
                ),
            )
        write = await _FencedCreate.start(call)
        if isinstance(write, MutationAttempt):
            return write
        budget = _attempt_budget(call)
        token, rejected = await self.client._authorize(call, operation)
        accepted_task_id = write.accepted_task_id()
        if accepted_task_id:
            return await self._read_accepted_task(token, rejected, budget, accepted_task_id)
        if rejected is not None:
            return await write.credential_failure(rejected)
        assert token is not None
        trace = _RequestDispatchTrace()
        dispatched = await write.dispatch(
            lambda _deadline: self.client._send(
                operation,
                token,
                "POST",
                "/tasks",
                payload,
                str(call.idempotency_key),
                budget=budget,
                is_write=True,
                trace=trace,
            ),
            trace,
        )
        if isinstance(dispatched, MutationAttempt):
            return dispatched
        answer = dispatched
        if answer.failure is not None:
            return await write.attempt_for_unaccepted_create(answer)
        task = _decode_task(answer.body)
        if task is not None:
            await write.record_accepted_task(task.id)
            return MutationAttempt.branch_result("created", task, Receipt())
        try:
            task_id = json.loads(answer.body).get("id")
        except (ValueError, AttributeError):
            task_id = None
        if not _valid_task_id(task_id):
            # A 2xx means Todoist accepted the creation, so a resend could create a second task.
            return MutationAttempt.uncertain(
                Task(),
                _failure(
                    operation,
                    FailureKind.PROTOCOL,
                    "Todoist accepted the creation without a usable task, so the task is unconfirmed",
                ),
                Receipt(),
            )
        is_task_id_saved = await write.record_accepted_task(task_id)
        read, read_task = await self.client._task_request(operation, token, "GET", task_id, budget=budget)
        if read.failure is None:
            return MutationAttempt.branch_result("created", read_task or Task(), Receipt())
        if is_task_id_saved and not read.local_defect and (read.transient or read.status == 429):
            # The next attempt reads the saved task ID back instead of resending.
            return MutationAttempt.retry(read.failure, read.retry_after)
        return MutationAttempt.uncertain(
            Task(),
            _failure(
                operation,
                FailureKind.PROTOCOL,
                f"Todoist accepted the creation of task {task_id} but it could not "
                "be read back in this attempt, so the task is unconfirmed",
            ),
            Receipt(),
        )

    async def _read_accepted_task(
        self, token: str | None, rejected: _Exchange | None, budget: _AttemptBudget, task_id: str
    ) -> MutationAttempt[Task]:
        """Read back the task an earlier attempt saved; never resend it."""
        operation = "createTask"
        if rejected is not None:
            read, read_task = rejected, None
        else:
            assert token is not None
            read, read_task = await self.client._task_request(operation, token, "GET", task_id, budget=budget)
        if read.failure is None:
            return MutationAttempt.branch_result("created", read_task or Task(), Receipt())
        if not read.local_defect and (read.transient or read.status == 429):
            return MutationAttempt.retry(read.failure, read.retry_after)
        return MutationAttempt.uncertain(
            Task(),
            _failure(
                operation,
                FailureKind.PROTOCOL,
                f"Todoist accepted the creation of task {task_id} in an earlier attempt "
                "but it could not be read back, so the task is unconfirmed",
            ),
            Receipt(),
        )


class DeleteTaskOperation:
    """Delete an immutable task ID with safe retries."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return DELETE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteTaskInput) -> IdempotencyKey:
        """Preserve the Dex Call ID for repeated deletion."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteTaskInput) -> MutationAttempt[DeleteTaskOutcome]:
        """Return deleted, already absent, rejection, defect, or retry."""
        operation = "deleteTask"
        if not _valid_task_id(input.task_id):
            return MutationAttempt.branch_result(
                "defect",
                DeleteTaskOutcome(),
                Receipt(),
                _failure(operation, FailureKind.VALIDATION, "taskId must be a non-empty opaque task ID"),
            )
        budget = _attempt_budget(call)
        token, rejected = await self.client._authorize(call, operation)
        if rejected is not None:
            answer = rejected
        else:
            assert token is not None
            answer = await self.client._send(
                operation, token, "DELETE", "/tasks/" + input.task_id, budget=budget
            )
        value = DeleteTaskOutcome(input.task_id)
        if answer.failure is None:
            return MutationAttempt.branch_result("deleted", value, Receipt())
        if answer.local_defect:
            return MutationAttempt.branch_result("defect", DeleteTaskOutcome(), Receipt(), answer.failure)
        if answer.transient or answer.status == 429:
            return MutationAttempt.retry(answer.failure, answer.retry_after)
        if answer.status == 404:
            return MutationAttempt.branch_result("alreadyAbsent", value, Receipt(), answer.failure)
        if answer.status in DEFINITE_WRITE_REFUSAL_STATUSES:
            return MutationAttempt.branch_result(
                "providerRejected", DeleteTaskOutcome(), Receipt(), answer.failure
            )
        # Repeating a delete by immutable ID is safe, so an unknown outcome retries.
        return MutationAttempt.retry(answer.failure, answer.retry_after)


_TaskResult = TypeVar("_TaskResult", ClosedTask, ReopenedTask)


def _reject_non_json_number(token: str) -> None:
    raise ValueError("Invalid Todoist JSON number")


def _raw_member(document: str, key: str, *, case_sensitive: bool = True) -> str:
    """Retain the raw Sync acknowledgment so only Todoist's literal "ok" confirms a close."""
    decoder = json.JSONDecoder(parse_constant=_reject_non_json_number)
    whitespace = re.compile(r"[ \t\r\n]*")

    def skip(start: int) -> int:
        match = whitespace.match(document, start)
        assert match is not None
        return match.end()

    start = skip(0)
    if document[start : start + 1] != "{":
        raise ValueError("Expected a Todoist object")
    start = skip(start + 1)
    result = ""
    if document[start : start + 1] != "}":
        while True:
            name, end = decoder.raw_decode(document, start)
            separator = skip(end)
            if not isinstance(name, str) or document[separator : separator + 1] != ":":
                raise ValueError("Invalid Todoist object member")
            start = skip(separator + 1)
            _, end = decoder.raw_decode(document, start)
            if (name if case_sensitive else name.lower()) == key:
                result = document[start:end]
            separator = skip(end)
            if document[separator : separator + 1] == "}":
                start = separator
                break
            if document[separator : separator + 1] != ",":
                raise ValueError("Invalid Todoist object separator")
            start = skip(separator + 1)
    if skip(start + 1) != len(document) or not result:
        raise ValueError("Missing Todoist command status or trailing JSON")
    return result


def _provider_fields(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Expected a Todoist object")
    return {name.lower(): field for name, field in value.items()}


def _command_text(fields: dict[str, Any], name: str) -> str:
    value = fields.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Invalid Todoist command status")
    return value


def _task_write_failure(answer: _Exchange, output: _TaskResult) -> MutationAttempt[_TaskResult] | None:
    if answer.failure is None:
        return None
    if answer.local_defect:
        return MutationAttempt.branch_result("defect", output, Receipt(), answer.failure)
    if not answer.transient and answer.status in DEFINITE_WRITE_REFUSAL_STATUSES:
        try:
            fields = _provider_fields(
                json.loads(
                    answer.body.decode("utf-8", errors="replace"), parse_constant=_reject_non_json_number
                )
            )
            error, code, task_id = (_command_text(fields, key) for key in ("error", "error_code", "id"))
            if not task_id and (error or code):
                branch = "notFound" if answer.status == 404 else "providerRejected"
                return MutationAttempt.branch_result(branch, output, Receipt(), answer.failure)
        except (ValueError, RecursionError):
            pass  # A proxy error or incomplete response cannot prove refusal.
    return MutationAttempt.retry(answer.failure, answer.retry_after)


class CloseTaskOperation:
    """Close one task with a Sync command deduplicated by the stable Dex Call ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest closeTask contract."""
        return CLOSE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CloseTaskInput) -> IdempotencyKey:
        """Use the same Todoist command UUID on each attempt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CloseTaskInput) -> MutationAttempt[ClosedTask]:
        """Send the close command and interpret the status for this call only."""
        if not _valid_task_id(input.task_id):
            return MutationAttempt.branch_result(
                "defect",
                ClosedTask(),
                Receipt(),
                _failure("closeTask", FailureKind.VALIDATION, "Invalid Todoist task ID"),
            )
        budget = _attempt_budget(call)
        token, answer = await self.client._authorize(call, "closeTask")
        if answer is None:
            assert token is not None
            commands = [{"type": "item_close", "uuid": call.id, "args": {"id": input.task_id}}]
            body = urlencode({"commands": json.dumps(commands, separators=(",", ":"))}).encode()
            answer = await self.client._send("closeTask", token, "POST", "/sync", body, budget=budget)
        failed = _task_write_failure(answer, ClosedTask())
        if failed is not None:
            return failed
        retry: MutationAttempt[ClosedTask] = MutationAttempt.retry(
            _failure("closeTask", FailureKind.PROTOCOL, "Todoist did not confirm the close command")
        )
        try:
            statuses = _raw_member(
                answer.body.decode("utf-8", errors="replace"), "sync_status", case_sensitive=False
            )
            status = _raw_member(statuses, call.id)
            if status == '"ok"':
                receipt = Receipt(
                    call_id=call.id,
                    provider="todoist",
                    observed_at=datetime.now(UTC),
                    idempotency_key=call.idempotency_key,
                    provider_object_id=input.task_id,
                )
                return MutationAttempt.branch_result("closed", ClosedTask(input.task_id), receipt)
            fields = _provider_fields(json.loads(status))
            error, code = (_command_text(fields, key) for key in ("error", "error_code"))
            http = fields.get("http_code")
            if http is not None and (type(http) is not int or not -(2**63) <= http < 2**63):
                return retry
            if http == 404 or "item_not_found" in (error.lower(), code.lower()):
                return MutationAttempt.branch_result(
                    "notFound",
                    ClosedTask(),
                    Receipt(),
                    _failure("closeTask", FailureKind.NOT_FOUND, "Todoist found no task with that ID"),
                )
            if http in (400, 401, 403) and (error or code):
                return MutationAttempt.branch_result(
                    "providerRejected",
                    ClosedTask(),
                    Receipt(),
                    _failure(
                        "closeTask", FailureKind.PROVIDER_REJECTION, "Todoist rejected the close command"
                    ),
                )
        except (ValueError, RecursionError):
            return retry
        return retry


class ReopenTaskOperation:
    """Restore one completed task by its immutable task ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest reopenTask contract."""
        return REOPEN_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ReopenTaskInput) -> IdempotencyKey:
        """Identify the Dex call. The REST endpoint accepts no provider key."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: ReopenTaskInput) -> MutationAttempt[ReopenedTask]:
        """Retry an unknown outcome because reopening sets an absolute active state."""
        if not _valid_task_id(input.task_id):
            return MutationAttempt.branch_result(
                "defect",
                ReopenedTask(),
                Receipt(),
                _failure("reopenTask", FailureKind.VALIDATION, "Invalid Todoist task ID"),
            )
        budget = _attempt_budget(call)
        token, answer = await self.client._authorize(call, "reopenTask")
        if answer is None:
            assert token is not None
            answer = await self.client._send(
                "reopenTask", token, "POST", "/tasks/" + input.task_id + "/reopen", budget=budget
            )
        failed = _task_write_failure(answer, ReopenedTask())
        if failed is not None:
            return failed
        return MutationAttempt.branch_result("reopened", ReopenedTask(input.task_id), Receipt())
