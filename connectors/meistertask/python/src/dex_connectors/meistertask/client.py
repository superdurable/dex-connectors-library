# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded MeisterTask task reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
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

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_TASK_DEFINITION
from .models import GetTaskInput, TaskSummary

if TYPE_CHECKING:
    from . import limited, mutations, queries


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    provably_not_sent: bool = False


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "meistertask", "getTask", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[TaskSummary]:
    return QueryAttempt.branch_result(branch, TaskSummary(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[TaskSummary]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_task_id(task_id: object) -> bool:
    return (
        isinstance(task_id, str)
        and 1 <= len(task_id) <= 10
        and task_id.isascii()
        and task_id[0] != "0"
        and task_id.isdecimal()
        and int(task_id) <= 2147483647
    )


def _decode_task(body: bytes, requested_task_id: str) -> TaskSummary:
    raw: Any = json.loads(body)
    if not isinstance(raw, dict):
        raise ValueError("task data missing")
    if type(raw.get("id")) is not int or str(raw["id"]) != requested_task_id:
        raise ValueError("task identity does not match request")
    status = raw.get("status")
    name = raw.get("name")
    if type(status) is not int or status < 0:
        raise ValueError("task status is invalid")
    if not isinstance(name, str) or not name:
        raise ValueError("task name is invalid")
    return TaskSummary(requested_task_id, name, str(status))


class Client:
    """Resolve an API token per call and read selected task metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("MeisterTask configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("MeisterTask request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_task(self) -> GetTaskOperation:
        """Bind the getTask Query to this client."""
        return GetTaskOperation(self)

    def list_checklist_items(self) -> queries.ListChecklistItemsOperation:
        """Bind the listChecklistItems Query to this client."""
        from .queries import ListChecklistItemsOperation

        return ListChecklistItemsOperation(self)

    def get_checklist_item(self) -> queries.GetChecklistItemOperation:
        """Bind the getChecklistItem Query to this client."""
        from .queries import GetChecklistItemOperation

        return GetChecklistItemOperation(self)

    def list_task_checklists(self) -> queries.ListTaskChecklistsOperation:
        """Bind the listTaskChecklists Query to this client."""
        from .queries import ListTaskChecklistsOperation

        return ListTaskChecklistsOperation(self)

    def get_checklist(self) -> queries.GetChecklistOperation:
        """Bind the getChecklist Query to this client."""
        from .queries import GetChecklistOperation

        return GetChecklistOperation(self)

    def list_project_labels(self) -> queries.ListProjectLabelsOperation:
        """Bind the listProjectLabels Query to this client."""
        from .queries import ListProjectLabelsOperation

        return ListProjectLabelsOperation(self)

    def list_task_labels(self) -> queries.ListTaskLabelsOperation:
        """Bind the listTaskLabels Query to this client."""
        from .queries import ListTaskLabelsOperation

        return ListTaskLabelsOperation(self)

    def list_comments(self) -> queries.ListCommentsOperation:
        """Bind the listComments Query to this client."""
        from .queries import ListCommentsOperation

        return ListCommentsOperation(self)

    def get_comment(self) -> queries.GetCommentOperation:
        """Bind the getComment Query to this client."""
        from .queries import GetCommentOperation

        return GetCommentOperation(self)

    def list_sections(self) -> queries.ListSectionsOperation:
        """Bind the listSections Query to this client."""
        from .queries import ListSectionsOperation

        return ListSectionsOperation(self)

    def get_section(self) -> queries.GetSectionOperation:
        """Bind the getSection Query to this client."""
        from .queries import GetSectionOperation

        return GetSectionOperation(self)

    def list_projects(self) -> queries.ListProjectsOperation:
        """Bind the listProjects Query to this client."""
        from .queries import ListProjectsOperation

        return ListProjectsOperation(self)

    def get_project(self) -> queries.GetProjectOperation:
        """Bind the getProject Query to this client."""
        from .queries import GetProjectOperation

        return GetProjectOperation(self)

    def list_tasks(self) -> queries.ListTasksOperation:
        """Bind the listTasks Query to this client."""
        from .queries import ListTasksOperation

        return ListTasksOperation(self)

    def update_checklist_item(self) -> mutations.UpdateChecklistItemOperation:
        """Bind the updateChecklistItem Mutation to this client."""
        from .mutations import UpdateChecklistItemOperation

        return UpdateChecklistItemOperation(self)

    def delete_checklist_item(self) -> mutations.DeleteChecklistItemOperation:
        """Bind the deleteChecklistItem Mutation to this client."""
        from .mutations import DeleteChecklistItemOperation

        return DeleteChecklistItemOperation(self)

    def update_checklist(self) -> mutations.UpdateChecklistOperation:
        """Bind the updateChecklist Mutation to this client."""
        from .mutations import UpdateChecklistOperation

        return UpdateChecklistOperation(self)

    def delete_checklist(self) -> mutations.DeleteChecklistOperation:
        """Bind the deleteChecklist Mutation to this client."""
        from .mutations import DeleteChecklistOperation

        return DeleteChecklistOperation(self)

    def remove_task_label(self) -> mutations.RemoveTaskLabelOperation:
        """Bind the removeTaskLabel Mutation to this client."""
        from .mutations import RemoveTaskLabelOperation

        return RemoveTaskLabelOperation(self)

    def delete_comment(self) -> mutations.DeleteCommentOperation:
        """Bind the deleteComment Mutation to this client."""
        from .mutations import DeleteCommentOperation

        return DeleteCommentOperation(self)

    def update_section(self) -> mutations.UpdateSectionOperation:
        """Bind the updateSection Mutation to this client."""
        from .mutations import UpdateSectionOperation

        return UpdateSectionOperation(self)

    def update_project(self) -> mutations.UpdateProjectOperation:
        """Bind the updateProject Mutation to this client."""
        from .mutations import UpdateProjectOperation

        return UpdateProjectOperation(self)

    def update_task(self) -> mutations.UpdateTaskOperation:
        """Bind the updateTask Mutation to this client."""
        from .mutations import UpdateTaskOperation

        return UpdateTaskOperation(self)

    def create_checklist_item(self) -> limited.CreateChecklistItemOperation:
        """Bind the createChecklistItem Mutation to this client."""
        from .limited import CreateChecklistItemOperation

        return CreateChecklistItemOperation(self)

    def create_task_checklist(self) -> limited.CreateTaskChecklistOperation:
        """Bind the createTaskChecklist Mutation to this client."""
        from .limited import CreateTaskChecklistOperation

        return CreateTaskChecklistOperation(self)

    def add_task_label(self) -> limited.AddTaskLabelOperation:
        """Bind the addTaskLabel Mutation to this client."""
        from .limited import AddTaskLabelOperation

        return AddTaskLabelOperation(self)

    def create_comment(self) -> limited.CreateCommentOperation:
        """Bind the createComment Mutation to this client."""
        from .limited import CreateCommentOperation

        return CreateCommentOperation(self)

    def create_section(self) -> limited.CreateSectionOperation:
        """Bind the createSection Mutation to this client."""
        from .limited import CreateSectionOperation

        return CreateSectionOperation(self)

    def create_project(self) -> limited.CreateProjectOperation:
        """Bind the createProject Mutation to this client."""
        from .limited import CreateProjectOperation

        return CreateProjectOperation(self)

    def create_task(self) -> limited.CreateTaskOperation:
        """Bind the createTask Mutation to this client."""
        from .limited import CreateTaskOperation

        return CreateTaskOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, task_id: str) -> _Exchange:
        return await self._get_path(call, "/tasks/" + quote(task_id, safe=""))

    async def _get_path(self, call: Call, path: str) -> _Exchange:
        return await self._request(call, "GET", path)

    async def _resolve_token(self, call: Call) -> str | None:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return None
        return token or None

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: dict[str, str | int] | None = None,
        *,
        api_token: str | None = None,
    ) -> _Exchange:
        if api_token is None:
            api_token = await self._resolve_token(call)
        if api_token is None or not is_header_safe_credential(api_token):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                json=payload,
                headers={"Accept": "application/json", "Authorization": "Bearer " + api_token},
            )
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError as error:
            return _Exchange(error="request", provably_not_sent=error.provably_not_sent)
        except (httpx.HTTPError, ValueError):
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
                "task ID must be a positive 32-bit decimal integer",
            )
        exchange = await self.client._get(call, input.task_id)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "MeisterTask credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "MeisterTask request failed")
        if exchange.status == 429:
            return _retry(
                FailureKind.RATE_LIMIT, "MeisterTask rate limited the request", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "MeisterTask is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "MeisterTask did not expose the task")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"MeisterTask rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "MeisterTask response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "MeisterTask response was interrupted")
        try:
            task_summary = _decode_task(exchange.body, input.task_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "MeisterTask returned invalid task JSON")
        return QueryAttempt.branch_result("found", task_summary, Receipt())
