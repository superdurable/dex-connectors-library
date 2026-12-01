# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Wrike task reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote, urlencode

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
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    CREATE_TASK_DEFINITION,
    DELETE_TASK_DEFINITION,
    GET_TASK_DEFINITION,
    LIST_TASKS_DEFINITION,
    UPDATE_TASK_DEFINITION,
)
from .models import (
    CreateTaskInput,
    DeleteTaskInput,
    GetTaskInput,
    ListTasksInput,
    TaskPage,
    TaskStatus,
    UpdateTaskInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "wrike", "getTask", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[TaskStatus]:
    return QueryAttempt.branch_result(branch, TaskStatus(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[TaskStatus]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_task_id(task_id: object) -> bool:
    return (
        isinstance(task_id, str)
        and 1 <= len(task_id) <= 256
        and task_id not in {".", ".."}
        and all(
            character in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:.="
            for character in task_id
        )
    )


def _task_envelope(body: bytes) -> dict[str, Any]:
    document = json.loads(body)
    if (
        not isinstance(document, dict)
        or document.get("kind") != "tasks"
        or not isinstance(document.get("data"), list)
    ):
        raise ValueError("task data missing")
    return document


def _task_status(data: object) -> TaskStatus:
    if (
        not isinstance(data, dict)
        or not _valid_task_id(data.get("id"))
        or not isinstance(data.get("title"), str)
        or not data["title"].strip()
        or not isinstance(data.get("status"), str)
        or not data["status"]
    ):
        raise ValueError("task identity, title, or status missing")
    return TaskStatus(data["id"], data["title"], data["status"])


def _single_task(body: bytes) -> TaskStatus:
    tasks = _task_envelope(body)["data"]
    if len(tasks) != 1:
        raise ValueError("expected one task")
    return _task_status(tasks[0])


def _task_path(task_id: str) -> str:
    return "/tasks/" + quote(task_id, safe=":=")


def _folder_path(folder_id: str, parameters: dict[str, str]) -> str:
    query = urlencode(sorted(parameters.items()))
    return "/folders/" + quote(folder_id, safe=":=") + "/tasks" + ("?" + query if query else "")


class Client:
    """Resolve an API token per call and read selected task metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Wrike configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Wrike request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_task(self) -> GetTaskOperation:
        """Bind the getTask Query to this client."""
        return GetTaskOperation(self)

    def create_task(self) -> CreateTaskOperation:
        """Bind the CreateTask operation to this client."""
        return CreateTaskOperation(self)

    def delete_task(self) -> DeleteTaskOperation:
        """Bind the DeleteTask operation to this client."""
        return DeleteTaskOperation(self)

    def list_tasks(self) -> ListTasksOperation:
        """Bind the ListTasks operation to this client."""
        return ListTasksOperation(self)

    def update_task(self) -> UpdateTaskOperation:
        """Bind the UpdateTask operation to this client."""
        return UpdateTaskOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _api_token(self, call: Call) -> str:
        try:
            credential = await self.credentials.resolve(call)
            api_token = credential.api_token.reveal()
        except Exception:
            return ""
        return api_token if is_header_safe_credential(api_token) else ""

    async def _request(
        self, call: Call, method: str, path: str, *, api_token: str | None = None
    ) -> _Exchange:
        api_token = await self._api_token(call) if api_token is None else api_token
        if not api_token:
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={"Accept": "application/json", "Authorization": "Bearer " + api_token},
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetTaskOperation:
    """Read one task's ID, title, and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query task."""
        return GET_TASK_DEFINITION

    async def invoke(self, call: Call, input: GetTaskInput) -> QueryAttempt[TaskStatus]:
        """Classify task lookup outcomes consistently with Go."""
        if not isinstance(input, GetTaskInput) or not _valid_task_id(input.task_id):
            return _branch(
                "defect",
                FailureKind.VALIDATION,
                "task ID must be 1–256 URL-safe characters",
            )
        exchange = await self.client._request(call, "GET", _task_path(input.task_id))
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Wrike credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Wrike request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Wrike rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(FailureKind.AVAILABILITY, "Wrike is temporarily unavailable", exchange.retry_after)
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "Wrike did not expose the task")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Wrike rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Wrike response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Wrike response was interrupted")
        try:
            task_status = _single_task(exchange.body)
            if task_status.id != input.task_id or not task_status.status.strip():
                raise ValueError("unexpected task identity or status")
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Wrike returned invalid task JSON")
        return QueryAttempt.branch_result("found", task_status, Receipt())


class ListTasksOperation:
    """Read a bounded page of task identities from a folder."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return LIST_TASKS_DEFINITION

    async def invoke(self, call: Call, input: ListTasksInput) -> QueryAttempt[TaskPage]:
        """Request one page and preserve its opaque continuation token."""

        def fail(branch: str, kind: FailureKind, message: str) -> QueryAttempt[TaskPage]:
            return QueryAttempt.branch_result(
                branch, TaskPage(), Receipt(), Failure(kind, "wrike", "listTasks", message)
            )

        if (
            not _valid_task_id(input.folder_id)
            or not 0 <= input.page_size <= 1000
            or len(input.next_page_token.encode()) > 2048
        ):
            return fail("defect", FailureKind.VALIDATION, "folder ID or pagination is invalid")
        parameters = {
            name: str(value)
            for name, value in (
                ("title", input.title),
                ("pageSize", input.page_size),
                ("nextPageToken", input.next_page_token),
            )
            if value
        }
        reply = await self.client._request(call, "GET", _folder_path(input.folder_id, parameters))
        if reply.error == "credential":
            return fail("defect", FailureKind.AUTHENTICATION, "Wrike credentials are unavailable")
        if reply.error == "request":
            return QueryAttempt.retry(
                Failure(FailureKind.TRANSPORT, "wrike", "listTasks", "Wrike request failed")
            )
        if reply.status == 429 or reply.status == 408 or reply.status >= 500:
            kind = FailureKind.RATE_LIMIT if reply.status == 429 else FailureKind.AVAILABILITY
            return QueryAttempt.retry(
                Failure(kind, "wrike", "listTasks", "Wrike is temporarily unavailable"), reply.retry_after
            )
        if reply.status != 200:
            return fail(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Wrike rejected HTTP {reply.status}"
            )
        if reply.error == "too_large":
            return fail(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Wrike response exceeded the configured limit",
            )
        if reply.error:
            return QueryAttempt.retry(
                Failure(FailureKind.TRANSPORT, "wrike", "listTasks", "Wrike response was interrupted")
            )
        try:
            page = _task_envelope(reply.body)
            cursor = page.get("nextPageToken")
            if cursor is not None and not isinstance(cursor, str):
                raise ValueError("invalid next page token")
            return QueryAttempt.branch_result(
                "found", TaskPage(tuple(_task_status(task) for task in page["data"]), cursor or ""), Receipt()
            )
        except ValueError:
            return fail("invalidResponse", FailureKind.PROTOCOL, "Wrike returned invalid task page JSON")


class CreateTaskOperation:
    """Create a task with a durable bound on possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract."""
        return CREATE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateTaskInput) -> IdempotencyKey:
        """Use the Dex call ID to correlate durable dispatch attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateTaskInput) -> MutationAttempt[TaskStatus]:
        """Create a task in a folder and use any recorded provider ID for read-back."""
        if not _valid_task_id(input.folder_id) or not input.title.strip():
            return _write_failure(
                "createTask", "defect", FailureKind.VALIDATION, "folder ID and title are required"
            )
        parameters = {"title": input.title}
        if input.description:
            parameters["description"] = input.description
        return await _write_task(
            self.client, call, "createTask", "POST", _folder_path(input.folder_id, parameters), "created"
        )


class UpdateTaskOperation:
    """Replace a task's title or status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract."""
        return UPDATE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateTaskInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this repeat-safe write."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateTaskInput) -> MutationAttempt[TaskStatus]:
        """Send one absolute task update."""
        if (
            not _valid_task_id(input.task_id)
            or not (input.title or input.status)
            or (input.status and input.status not in _TASK_STATUSES)
        ):
            return _write_failure(
                "updateTask", "defect", FailureKind.VALIDATION, "task ID, title, or status is invalid"
            )
        parameters = {
            name: value for name, value in (("title", input.title), ("status", input.status)) if value
        }
        path = _task_path(input.task_id) + "?" + urlencode(sorted(parameters.items()))
        return await _write_task(self.client, call, "updateTask", "PUT", path, "updated")


class DeleteTaskOperation:
    """Move a task to the Recycle Bin by stable ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract."""
        return DELETE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteTaskInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this repeat-safe write."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteTaskInput) -> MutationAttempt[TaskStatus]:
        """Send one delete request and validate the returned task."""
        if not _valid_task_id(input.task_id):
            return _write_failure("deleteTask", "defect", FailureKind.VALIDATION, "task ID is invalid")
        return await _write_task(
            self.client, call, "deleteTask", "DELETE", _task_path(input.task_id), "deleted"
        )


_TASK_STATUSES = frozenset({"Active", "Deferred", "Completed", "Cancelled"})
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


async def _write_task(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    success: str,
) -> MutationAttempt[TaskStatus]:
    fence = None
    prior_sends = 0
    if operation == "createTask":
        try:
            fence = Fence(
                call, CREATE_TASK_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _write_failure(
                operation, "defect", FailureKind.LOCAL_DEFECT, "dispatch fence is unavailable"
            )
        decision = await fence.decide()
        if decision.marker and decision.marker.provider_id:
            return await _read_back_task(client, call, decision.marker.provider_id)
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _write_retry(
                operation, FailureKind.AVAILABILITY, "task dispatch checkpoint is unavailable"
            )
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _write_uncertain(
                FailureKind.TRANSPORT, "task create outcome cannot be confirmed after the send cap"
            )
        prior_sends = decision.prior_send_upper_bound

    token = await client._api_token(call)
    if not token:
        if prior_sends:
            return _write_retry(operation, FailureKind.AUTHENTICATION, "Wrike credentials are unavailable")
        if fence is not None:
            try:
                await fence.record_not_sent()
            except Exception:
                return _write_retry(
                    operation, FailureKind.AVAILABILITY, "credential checkpoint is unavailable"
                )
        return _write_failure(
            operation, "defect", FailureKind.AUTHENTICATION, "Wrike credentials are unavailable"
        )

    async def send(_deadline: datetime) -> _Exchange:
        return await client._request(call, method, path, api_token=token)

    try:
        reply = await fence.dispatch(send) if fence is not None else await send(datetime.now(UTC))
    except (CheckpointError, InsufficientAttemptTimeError):
        return _write_retry(operation, FailureKind.AVAILABILITY, "provider request was not sent")
    except TimeoutError:
        return _write_retry(operation, FailureKind.TRANSPORT, "Wrike write failed")
    if reply.error == "request":
        return _write_retry(operation, FailureKind.TRANSPORT, "Wrike write failed")
    if reply.status in (429, 503):
        if fence is not None and not await _record_can_resend(fence):
            return _write_retry(operation, FailureKind.AVAILABILITY, "retry checkpoint is unavailable")
        kind = FailureKind.RATE_LIMIT if reply.status == 429 else FailureKind.AVAILABILITY
        return _write_retry(operation, kind, "Wrike asked to retry the write", reply.retry_after)
    if not 200 <= reply.status < 300:
        if prior_sends or not _is_definite_refusal(reply):
            return _write_retry(operation, FailureKind.AVAILABILITY, "Wrike write outcome is unknown")
        if fence is not None and not await _record_can_resend(fence):
            return _write_retry(operation, FailureKind.AVAILABILITY, "refusal checkpoint is unavailable")
        if reply.status == 404 and operation != "createTask":
            return _write_failure(operation, "notFound", FailureKind.NOT_FOUND, "Wrike task was not found")
        return _write_failure(
            operation,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Wrike rejected HTTP {reply.status}",
        )
    if reply.error:
        return _write_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, "Wrike write response exceeded the configured limit"
        )
    if token.encode() in reply.body:
        return _write_retry(operation, FailureKind.PROTOCOL, "Wrike write response could not be trusted")
    try:
        task = _single_task(reply.body)
    except ValueError:
        return _write_retry(operation, FailureKind.PROTOCOL, "Wrike write response is invalid")
    if fence is not None:
        try:
            await fence.record_provider_id(task.id)
        except Exception:
            return _write_retry(
                operation, FailureKind.AVAILABILITY, "task identity checkpoint is unavailable"
            )
    return MutationAttempt.branch_result(success, task, Receipt())


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except Exception:
        return False
    return True


async def _read_back_task(client: Client, call: Call, task_id: str) -> MutationAttempt[TaskStatus]:
    if not _valid_task_id(task_id):
        return _write_uncertain(FailureKind.PROTOCOL, "created task could not be confirmed")
    reply = await client._request(call, "GET", _task_path(task_id))
    if reply.error or reply.status == 429 or reply.status >= 500:
        return _write_retry("createTask", FailureKind.AVAILABILITY, "created task read-back is unavailable")
    if reply.status == 200:
        try:
            task = _single_task(reply.body)
            if task.id == task_id:
                return MutationAttempt.branch_result("created", task, Receipt())
        except ValueError:
            pass
    return _write_uncertain(FailureKind.PROTOCOL, "created task could not be confirmed")


def _is_definite_refusal(reply: _Exchange) -> bool:
    if reply.error or reply.status not in _REFUSAL_STATUSES:
        return False
    try:
        doc = json.loads(reply.body)
    except ValueError:
        return False
    return (
        isinstance(doc, dict)
        and "id" not in doc
        and "data" not in doc
        and all(isinstance(doc.get(key), str) and doc[key] for key in ("error", "errorDescription"))
    )


def _write_failure(
    operation: str, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[TaskStatus]:
    return MutationAttempt.branch_result(
        branch, TaskStatus(), Receipt(), Failure(kind, "wrike", operation, message)
    )


def _write_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[TaskStatus]:
    return MutationAttempt.retry(Failure(kind, "wrike", operation, message), delay)


def _write_uncertain(kind: FailureKind, message: str) -> MutationAttempt[TaskStatus]:
    return MutationAttempt.uncertain(TaskStatus(), Failure(kind, "wrike", "createTask", message), Receipt())
