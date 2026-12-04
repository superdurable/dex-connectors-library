# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Teamwork task reads with Go-compatible outcomes."""

from __future__ import annotations

import base64
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from typing import Any, TypeVar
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
    ReauthorizationRequiredError,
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
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    CREATE_PROJECT_DEFINITION,
    CREATE_TASK_DEFINITION,
    DELETE_TASK_DEFINITION,
    GET_PROJECT_DEFINITION,
    GET_TASK_DEFINITION,
    LIST_PROJECTS_DEFINITION,
    LIST_TASKS_DEFINITION,
    UPDATE_PROJECT_DEFINITION,
    UPDATE_TASK_DEFINITION,
)
from .models import (
    CreateProjectInput,
    CreateTaskInput,
    DeleteTaskInput,
    DeleteTaskOutput,
    GetProjectInput,
    GetTaskInput,
    ListProjectsInput,
    ListTasksInput,
    ProjectID,
    ProjectPage,
    ProjectSummary,
    TaskPage,
    TaskSummary,
    UpdateProjectInput,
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
    return Failure(kind, "teamwork", "getTask", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[TaskSummary]:
    return QueryAttempt.branch_result(branch, TaskSummary(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[TaskSummary]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_task_id(task_id: object) -> bool:
    return (
        isinstance(task_id, str)
        and 1 <= len(task_id) <= 19
        and task_id[0] != "0"
        and task_id.isascii()
        and task_id.isdecimal()
        and int(task_id) <= 9007199254740991
    )


def _decode_task(body: bytes, requested_task_id: str) -> TaskSummary:
    raw: Any = json.loads(body)
    if not isinstance(raw, dict):
        raise ValueError("task data missing")
    task = raw.get("task")
    if (
        not isinstance(task, dict)
        or type(task.get("id")) is not int
        or task["id"] != int(requested_task_id)
        or not isinstance(task.get("status"), str)
        or not task["status"].strip()
        or not isinstance(task.get("name"), str)
        or not task["name"].strip()
    ):
        raise ValueError("task identity, name, or status missing")
    return TaskSummary(requested_task_id, task["name"], task["status"])


class Client:
    """Resolve an API token per call and execute bounded Teamwork requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Teamwork configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Teamwork request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_task(self) -> GetTaskOperation:
        """Bind the getTask Query to this client."""
        return GetTaskOperation(self)

    def list_tasks(self) -> ListTasksOperation:
        """List one page of Teamwork task summaries."""
        return ListTasksOperation(self)

    def create_task(self) -> CreateTaskOperation:
        """Create one task in a Teamwork task list."""
        return CreateTaskOperation(self)

    def update_task(self) -> UpdateTaskOperation:
        """Replace the name of a Teamwork task."""
        return UpdateTaskOperation(self)

    def delete_task(self) -> DeleteTaskOperation:
        """Delete a Teamwork task by ID."""
        return DeleteTaskOperation(self)

    def list_projects(self) -> ListProjectsOperation:
        """List one page of Teamwork project summaries."""
        return ListProjectsOperation(self)

    def get_project(self) -> GetProjectOperation:
        """Read the identity, name, and status of a Teamwork project."""
        return GetProjectOperation(self)

    def create_project(self) -> CreateProjectOperation:
        """Create one Teamwork project."""
        return CreateProjectOperation(self)

    def update_project(self) -> UpdateProjectOperation:
        """Replace the name of a Teamwork project."""
        return UpdateProjectOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, task_id: str) -> _Exchange:
        return await self._request(call, "GET", "/projects/api/v3/tasks/" + quote(task_id, safe="") + ".json")

    async def _resolve_token(self, call: Call) -> str | None:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError, ReauthorizationRequiredError):
            return None
        return token if is_header_safe_credential(token) else None

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: dict[str, object] | None = None,
        deadline: datetime | None = None,
    ) -> _Exchange:
        token = await self._resolve_token(call)
        if token is None:
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Basic " + base64.b64encode((token + ":").encode()).decode(),
                },
                json=payload,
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
    """Read one task's ID, status, and name."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query task."""
        return GET_TASK_DEFINITION

    async def invoke(self, call: Call, input: GetTaskInput) -> QueryAttempt[TaskSummary]:
        """Classify task lookup outcomes consistently with Go."""
        if not isinstance(input, GetTaskInput) or not _valid_task_id(input.task_id):
            return _branch(
                "defect",
                FailureKind.VALIDATION,
                "task ID must be a positive decimal integer",
            )
        exchange = await self.client._get(call, input.task_id)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Teamwork credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Teamwork request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Teamwork rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Teamwork is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "Teamwork did not expose the task")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Teamwork rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Teamwork response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Teamwork response was interrupted")
        try:
            task_summary = _decode_task(exchange.body, input.task_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Teamwork returned invalid task JSON")
        return QueryAttempt.branch_result("found", task_summary, Receipt())


class ListTasksOperation:
    """List one page of Teamwork task summaries."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_TASKS_DEFINITION

    async def invoke(self, call: Call, input: ListTasksInput) -> QueryAttempt[TaskPage]:
        """Validate the input and classify the provider outcome."""
        page = _page_parameters(input.page, input.page_size)
        if page is None:
            return _query_branch(
                "listTasks", TaskPage(), "defect", FailureKind.VALIDATION, "invalid page selection"
            )
        number, size = page
        return await _query(
            self.client,
            call,
            "listTasks",
            _page_path("/projects/api/v3/tasks.json", number, size),
            "listed",
            TaskPage(),
            partial(_task_page, number),
        )


class CreateTaskOperation:
    """Create one task in a Teamwork task list."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return CREATE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateTaskInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateTaskInput) -> MutationAttempt[TaskSummary]:
        """Validate the input and classify the provider outcome."""
        if not _valid_task_id(input.tasklist_id) or not input.name.strip():
            return _mutation_branch(
                "createTask",
                TaskSummary(),
                "defect",
                FailureKind.VALIDATION,
                "task list ID and name are required",
            )
        return await _create(
            self.client,
            call,
            "createTask",
            "task",
            f"/projects/api/v3/tasklists/{input.tasklist_id}/tasks.json",
            input.name,
            self.definition(),
            TaskSummary(),
            _created_task,
        )


class UpdateTaskOperation:
    """Replace the name of a Teamwork task."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return UPDATE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateTaskInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateTaskInput) -> MutationAttempt[TaskSummary]:
        """Validate the input and classify the provider outcome."""
        operation = "updateTask"
        if not _valid_task_id(input.task_id) or not input.name.strip():
            return _mutation_branch(
                operation, TaskSummary(), "defect", FailureKind.VALIDATION, "task ID and name are required"
            )
        response = await self.client._request(
            call, "PATCH", f"/projects/api/v3/tasks/{input.task_id}.json", {"task": {"name": input.name}}
        )
        return _updated(operation, "task", response, TaskSummary(), partial(_matching_task, input.task_id))


class DeleteTaskOperation:
    """Delete a Teamwork task by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return DELETE_TASK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteTaskInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteTaskInput) -> MutationAttempt[DeleteTaskOutput]:
        """Validate the input and classify the provider outcome."""
        operation = "deleteTask"
        if not _valid_task_id(input.task_id):
            return _mutation_branch(
                operation, DeleteTaskOutput(), "defect", FailureKind.VALIDATION, "task ID is invalid"
            )
        response = await self.client._request(call, "DELETE", f"/projects/api/v3/tasks/{input.task_id}.json")
        retry = _retry_failure(operation, response)
        if retry:
            return MutationAttempt.retry(retry, response.retry_after)
        if response.error == "credential":
            return _mutation_branch(
                operation, DeleteTaskOutput(), "defect", FailureKind.AUTHENTICATION, "credentials unavailable"
            )
        refused = _is_definite_refusal(response)
        if (response.status == 204 and not response.error and not response.body) or (
            response.status == 404 and refused
        ):
            return MutationAttempt.branch_result("deleted", DeleteTaskOutput(input.task_id), Receipt())
        if refused:
            return _mutation_branch(
                operation,
                DeleteTaskOutput(),
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Teamwork rejected task delete",
            )
        return _mutation_retry(
            operation, FailureKind.AVAILABILITY, "task delete outcome unknown", response.retry_after
        )


class ListProjectsOperation:
    """List one page of Teamwork project summaries."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_PROJECTS_DEFINITION

    async def invoke(self, call: Call, input: ListProjectsInput) -> QueryAttempt[ProjectPage]:
        """Validate the input and classify the provider outcome."""
        page = _page_parameters(input.page, input.page_size)
        if page is None:
            return _query_branch(
                "listProjects", ProjectPage(), "defect", FailureKind.VALIDATION, "invalid project page"
            )
        number, size = page
        return await _query(
            self.client,
            call,
            "listProjects",
            _page_path("/projects/api/v3/projects.json", number, size),
            "listed",
            ProjectPage(),
            partial(_project_page, number),
        )


class GetProjectOperation:
    """Read the identity, name, and status of a Teamwork project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_PROJECT_DEFINITION

    async def invoke(self, call: Call, input: GetProjectInput) -> QueryAttempt[ProjectSummary]:
        """Validate the input and classify the provider outcome."""
        if not _valid_task_id(input.project_id):
            return _query_branch(
                "getProject", ProjectSummary(), "defect", FailureKind.VALIDATION, "project ID invalid"
            )
        return await _query(
            self.client,
            call,
            "getProject",
            f"/projects/api/v3/projects/{input.project_id}.json",
            "found",
            ProjectSummary(),
            partial(_matching_project, input.project_id),
            has_not_found_branch=True,
        )


class CreateProjectOperation:
    """Create one Teamwork project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return CREATE_PROJECT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateProjectInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateProjectInput) -> MutationAttempt[ProjectID]:
        """Validate the input and classify the provider outcome."""
        if not input.name.strip():
            return _mutation_branch(
                "createProject", ProjectID(), "defect", FailureKind.VALIDATION, "project name required"
            )
        return await _create(
            self.client,
            call,
            "createProject",
            "project",
            "/projects.json",
            input.name,
            self.definition(),
            ProjectID(),
            _created_project,
        )


class UpdateProjectOperation:
    """Replace the name of a Teamwork project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return UPDATE_PROJECT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateProjectInput) -> IdempotencyKey:
        """Preserve one call identity across retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateProjectInput) -> MutationAttempt[ProjectID]:
        """Validate the input and classify the provider outcome."""
        operation = "updateProject"
        if not _valid_task_id(input.project_id) or not input.name.strip():
            return _mutation_branch(
                operation, ProjectID(), "defect", FailureKind.VALIDATION, "project ID and name required"
            )
        response = await self.client._request(
            call, "PUT", f"/projects/{input.project_id}.json", {"project": {"name": input.name}}
        )
        return _updated(
            operation, "project", response, ProjectID(), partial(_project_update, input.project_id)
        )


Output = TypeVar("Output")
Document = dict[str, object]
_REFUSALS = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


async def _query(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    success: str,
    empty: Output,
    decode: Callable[[Document], Output],
    has_not_found_branch: bool = False,
) -> QueryAttempt[Output]:
    response = await client._request(call, "GET", path)
    retry = _retry_failure(operation, response)
    if retry:
        return QueryAttempt.retry(retry, response.retry_after)
    if response.error == "credential":
        return _query_branch(
            operation, empty, "defect", FailureKind.AUTHENTICATION, "credentials unavailable"
        )
    if response.status == 404 and has_not_found_branch:
        return _query_branch(operation, empty, "notFound", FailureKind.NOT_FOUND, "project not found")
    if response.status != 200:
        return _query_branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            "Teamwork rejected the request",
        )
    if response.error:
        return _query_branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Teamwork response exceeded limit",
        )
    try:
        return QueryAttempt.branch_result(success, decode(_document(response.body)), Receipt())
    except ValueError:
        return _query_branch(
            operation, empty, "invalidResponse", FailureKind.PROTOCOL, "Teamwork response invalid"
        )


def _updated(
    operation: str,
    resource: str,
    response: _Exchange,
    empty: Output,
    decode: Callable[[Document], Output],
) -> MutationAttempt[Output]:
    retry = _retry_failure(operation, response)
    if retry:
        return MutationAttempt.retry(retry, response.retry_after)
    if response.error == "credential":
        return _mutation_branch(
            operation, empty, "defect", FailureKind.AUTHENTICATION, "credentials unavailable"
        )
    if response.status != 200:
        if _is_definite_refusal(response):
            if response.status == 404:
                return _mutation_branch(
                    operation, empty, "notFound", FailureKind.NOT_FOUND, f"{resource} not found"
                )
            return _mutation_branch(
                operation,
                empty,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Teamwork rejected {resource} update",
            )
        return _mutation_retry(
            operation, FailureKind.AVAILABILITY, f"{resource} update outcome unknown", response.retry_after
        )
    if response.error:
        return _mutation_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, f"{resource} response exceeded limit"
        )
    try:
        return MutationAttempt.branch_result("updated", decode(_document(response.body)), Receipt())
    except ValueError:
        return _mutation_retry(operation, FailureKind.PROTOCOL, f"{resource} response invalid")


async def _create(
    client: Client,
    call: Call,
    operation: str,
    resource: str,
    path: str,
    name: str,
    definition: MutationDefinition,
    empty: Output,
    decode: Callable[[Document], Output],
) -> MutationAttempt[Output]:
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(
            operation, empty, "defect", FailureKind.LOCAL_DEFECT, "create checkpoint unavailable"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _mutation_retry(operation, FailureKind.AVAILABILITY, "create checkpoint unavailable")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _create_uncertain(operation, empty, f"{resource} create could not be confirmed")
    prior = decision.prior_send_upper_bound
    final_send = prior + 1 >= call.max_sends
    try:
        response = await fence.dispatch(
            partial(client._request, call, "POST", path, {resource: {"name": name}})
        )
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _mutation_retry(operation, FailureKind.AVAILABILITY, f"{resource} create outcome unknown")
    except WriteWindowTimeoutError:
        if final_send:
            return _create_uncertain(operation, empty, f"{resource} create could not be confirmed")
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Teamwork request failed")
    can_resend = response.status in (429, 503)
    if can_resend:
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "retry checkpoint unavailable")
    retry = _retry_failure(operation, response)
    if retry:
        if final_send and not can_resend:
            return _create_uncertain(operation, empty, f"{resource} create could not be confirmed")
        return MutationAttempt.retry(retry, response.retry_after)
    if not prior and _is_definite_refusal(response):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            # A definite refusal still proves this request did not apply.
            pass
        return _mutation_branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Teamwork rejected {resource} create",
        )
    if response.error == "credential" or response.status >= 400:
        message = f"{resource} create outcome unknown"
        if final_send:
            return _create_uncertain(operation, empty, message)
        if resource == "task":
            return _mutation_retry(operation, FailureKind.AVAILABILITY, message, response.retry_after)
        return _mutation_retry(operation, FailureKind.PROTOCOL, message)
    if response.status != 201:
        message = f"{resource} create response unconfirmed"
    else:
        try:
            return MutationAttempt.branch_result("created", decode(_document(response.body)), Receipt())
        except ValueError:
            message = f"{resource} create response invalid"
    if final_send:
        return _create_uncertain(operation, empty, message)
    return _mutation_retry(operation, FailureKind.PROTOCOL, message)


def _create_uncertain(operation: str, empty: Output, message: str) -> MutationAttempt[Output]:
    return MutationAttempt.uncertain(
        empty, _operation_failure(operation, FailureKind.AVAILABILITY, message), Receipt()
    )


def _retry_failure(operation: str, response: _Exchange) -> Failure | None:
    if response.error == "request":
        return _operation_failure(operation, FailureKind.TRANSPORT, "Teamwork request failed")
    if response.status == 429:
        return _operation_failure(operation, FailureKind.RATE_LIMIT, "Teamwork rate limited the request")
    if response.status == 408 or response.status >= 500:
        return _operation_failure(operation, FailureKind.AVAILABILITY, "Teamwork is unavailable")
    if response.error == "interrupted":
        return _operation_failure(operation, FailureKind.TRANSPORT, "Teamwork response interrupted")
    return None


def _is_definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSALS:
        return False
    try:
        document = _document(response.body)
    except ValueError:
        return False
    return _field(document, "STATUS") == "ERROR" and _field(document, "id") in (None, "")


def _page_parameters(page: int, size: int) -> tuple[int, int] | None:
    if type(page) is not int or type(size) is not int or not 0 <= page < 1 << 63 or not 0 <= size <= 500:
        return None
    return page or 1, size or 50


def _page_path(path: str, page: int, size: int) -> str:
    return path + "?" + urlencode({"page": page, "pageSize": size})


def _document(body: bytes) -> Document:
    return _object(json.loads(body))


def _object(value: object) -> Document:
    if not isinstance(value, dict):
        raise ValueError
    return value


def _field(document: Document, name: str) -> object:
    folded = name.casefold()
    return next((value for key, value in reversed(document.items()) if key.casefold() == folded), None)


def _identity(document: Document) -> tuple[str, str, str]:
    identifier, name, status = (_field(document, key) for key in ("id", "name", "status"))
    if type(identifier) is not int or not 0 < identifier <= 9007199254740991:
        raise ValueError
    if not isinstance(name, str) or not name.strip() or not isinstance(status, str) or not status.strip():
        raise ValueError
    return str(identifier), name, status


def _entries(document: Document, field: str) -> list[Document]:
    entries = _field(document, field)
    if not isinstance(entries, list):
        raise ValueError
    return [_object(entry) for entry in entries]


def _task_page(page: int, document: Document) -> TaskPage:
    return TaskPage(tuple(TaskSummary(*_identity(entry)) for entry in _entries(document, "tasks")), page)


def _project_page(page: int, document: Document) -> ProjectPage:
    return ProjectPage(
        tuple(ProjectSummary(*_identity(entry)) for entry in _entries(document, "projects")), page
    )


def _created_task(document: Document) -> TaskSummary:
    return TaskSummary(*_identity(_object(_field(document, "task"))))


def _matching_task(task_id: str, document: Document) -> TaskSummary:
    summary = _created_task(document)
    if summary.id != task_id:
        raise ValueError
    return summary


def _matching_project(project_id: str, document: Document) -> ProjectSummary:
    summary = ProjectSummary(*_identity(_object(_field(document, "project"))))
    if summary.id != project_id:
        raise ValueError
    return summary


def _created_project(document: Document) -> ProjectID:
    project_id = _field(document, "id")
    if (
        not isinstance(project_id, str)
        or not _valid_task_id(project_id)
        or _field(document, "STATUS") != "Created"
    ):
        raise ValueError
    return ProjectID(project_id)


def _project_update(project_id: str, document: Document) -> ProjectID:
    if _field(document, "STATUS") != "OK":
        raise ValueError
    return ProjectID(project_id)


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "teamwork", operation, message)


def _query_branch(
    operation: str, empty: Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _operation_failure(operation, kind, message))


def _mutation_branch(
    operation: str, empty: Output, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, empty, Receipt(), _operation_failure(operation, kind, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_operation_failure(operation, kind, message), delay)
