# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Microsoft Graph To Do reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import quote, urlsplit

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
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
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    GET_LINKED_RESOURCE_DEFINITION,
    GET_TASK_DEFINITION,
    GET_TASK_LIST_DEFINITION,
    LIST_LINKED_RESOURCES_DEFINITION,
    LIST_TASK_LISTS_DEFINITION,
    LIST_TASKS_DEFINITION,
)
from .models import (
    GetLinkedResourceInput,
    GetTaskInput,
    GetTaskListInput,
    LinkedResource,
    LinkedResourcesPage,
    ListLinkedResourcesInput,
    ListTaskListsInput,
    ListTasksInput,
    Task,
    TaskList,
    TaskListsPage,
    TasksPage,
)

_GRAPH_ROOT = "https://graph.microsoft.com/v1.0"
_MAX_PAGES = 20
_MAX_ITEMS = 2000
_Output = TypeVar("_Output")


class _ReadFailure(Exception):
    def __init__(self, branch: str, kind: FailureKind, message: str, retry_after: float = 0) -> None:
        super().__init__(message)
        self.branch = branch
        self.kind = kind
        self.message = message
        self.retry_after = retry_after


def _attempt(operation: str, result: _ReadFailure, empty: _Output) -> QueryAttempt[_Output]:
    failure = Failure(result.kind, "microsoft-todo", operation, result.message)
    if not result.branch:
        return QueryAttempt.retry(failure, result.retry_after)
    return QueryAttempt.branch_result(result.branch, empty, Receipt(), failure)


def _decode_records(body: bytes) -> tuple[list[dict[str, Any]], str]:
    raw: Any = json.loads(body)
    if not isinstance(raw, dict) or not isinstance(raw.get("value"), list):
        raise ValueError("invalid collection")
    records = raw["value"]
    if not all(isinstance(record, dict) for record in records):
        raise ValueError("invalid collection item")
    next_link = raw.get("@odata.nextLink")
    if next_link is None:
        next_link = ""
    if not isinstance(next_link, str):
        raise ValueError("invalid next page")
    return records, next_link


class Client:
    """Read the signed-in person's To Do lists, tasks, and linked resources."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Microsoft To Do configuration and credentials are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes <= 0:
            raise ValueError("Microsoft To Do max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(15)
        self._owns_client = http_client is None

    def list_task_lists(self) -> ListTaskListsOperation:
        """Bind the listTaskLists Query."""
        return ListTaskListsOperation(self)

    def list_tasks(self) -> ListTasksOperation:
        """Bind the listTasks Query."""
        return ListTasksOperation(self)

    def get_task_list(self) -> GetTaskListOperation:
        """Bind the getTaskList Query."""
        return GetTaskListOperation(self)

    def get_task(self) -> GetTaskOperation:
        """Bind the getTask Query."""
        return GetTaskOperation(self)

    def list_linked_resources(self) -> ListLinkedResourcesOperation:
        """Bind the listLinkedResources Query."""
        return ListLinkedResourcesOperation(self)

    def get_linked_resource(self) -> GetLinkedResourceOperation:
        """Bind the getLinkedResource Query."""
        return GetLinkedResourceOperation(self)

    async def aclose(self) -> None:
        """Close only the HTTP client this connector constructed."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _resolve_credentials(self, call: Call) -> Credentials:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.access_token.reveal()
        except ReauthorizationRequiredError as error:
            raise _ReadFailure(
                "defect", FailureKind.AUTHENTICATION, "To Do connection needs authorization"
            ) from error
        except Exception as error:
            raise _ReadFailure("", FailureKind.TRANSPORT, "To Do credential refresh failed") from error
        if not is_header_safe_credential(token):
            raise _ReadFailure("defect", FailureKind.AUTHENTICATION, "To Do access token is unavailable")
        return credential

    async def _request(self, target: str, credential: Credentials) -> bytes:
        authorization = "Bearer " + credential.access_token.reveal()
        try:
            request = self.http_client.build_request(
                "GET", target, headers={"Authorization": authorization, "Accept": "application/json"}
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError) as error:
            raise _ReadFailure("", FailureKind.TRANSPORT, "Graph request failed") from error
        try:
            status = response.status_code
            if status in (408, 429) or status >= 500:
                delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                raise _ReadFailure("", FailureKind.AVAILABILITY, "Graph is temporarily unavailable", delay)
            if status == 404:
                raise _ReadFailure("notFound", FailureKind.NOT_FOUND, "To Do resource was not found")
            if status != 200:
                raise _ReadFailure(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "Graph rejected the request"
                )
            try:
                return await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError as error:
                raise _ReadFailure(
                    "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Graph response exceeded the limit"
                ) from error
            except ProviderTransportError as error:
                raise _ReadFailure("", FailureKind.TRANSPORT, "Graph response was interrupted") from error
        finally:
            await response.aclose()

    async def _read_one(self, call: Call, path: str, decode: Callable[[dict[str, Any]], _Output]) -> _Output:
        credential = await self._resolve_credentials(call)
        body = await self._request(_GRAPH_ROOT + path, credential)
        raw: Any = json.loads(body)
        if not isinstance(raw, dict):
            raise ValueError("invalid resource")
        _check_secret_reflection(raw, credential)
        return decode(raw)

    async def _read_collection(self, call: Call, path: str) -> list[dict[str, Any]]:
        credential = await self._resolve_credentials(call)
        target = _GRAPH_ROOT + path
        records: list[dict[str, Any]] = []
        seen: set[str] = set()
        for _page in range(_MAX_PAGES):
            if target in seen:
                raise _ReadFailure("invalidResponse", FailureKind.PROTOCOL, "Graph repeated a page")
            seen.add(target)
            body = await self._request(target, credential)
            try:
                page_records, next_link = _decode_records(body)
                _check_secret_reflection((page_records, next_link), credential)
            except (ValueError, TypeError, UnicodeDecodeError) as error:
                raise _ReadFailure(
                    "invalidResponse", FailureKind.PROTOCOL, "Graph returned invalid collection JSON"
                ) from error
            if len(records) + len(page_records) > _MAX_ITEMS:
                raise _ReadFailure(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Graph collection exceeded the item limit",
                )
            records.extend(page_records)
            if not next_link:
                return records
            try:
                parsed = urlsplit(next_link)
            except ValueError as error:
                raise _ReadFailure(
                    "invalidResponse", FailureKind.PROTOCOL, "Graph returned an unsafe next page URL"
                ) from error
            if (
                not next_link.startswith(_GRAPH_ROOT + "/")
                or parsed.netloc != "graph.microsoft.com"
                or parsed.path != "/v1.0" + path
                or "#" in next_link
            ):
                raise _ReadFailure(
                    "invalidResponse", FailureKind.PROTOCOL, "Graph returned an unsafe next page URL"
                )
            target = next_link
        raise _ReadFailure(
            "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Graph collection exceeded the page limit"
        )


class ListTaskListsOperation:
    """Read the signed-in person's bounded task-list collection."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Microsoft To Do client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_TASK_LISTS_DEFINITION

    async def invoke(self, call: Call, input: ListTaskListsInput) -> QueryAttempt[TaskListsPage]:
        """Classify Graph list and pagination outcomes consistently with Go."""
        try:
            records = await self.client._read_collection(call, "/me/todo/lists")
            lists = tuple(_decode_list(record) for record in records)
        except _ReadFailure as result:
            if result.branch == "notFound":
                result.branch = "providerRejected"
            return _attempt("listTaskLists", result, TaskListsPage())
        except (KeyError, TypeError, ValueError):
            return _attempt(
                "listTaskLists",
                _ReadFailure("invalidResponse", FailureKind.PROTOCOL, "Graph returned an invalid task list"),
                TaskListsPage(),
            )
        return QueryAttempt.branch_result("listed", TaskListsPage(lists), Receipt())


class ListTasksOperation:
    """Read the bounded tasks in one selected To Do list."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Microsoft To Do client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_TASKS_DEFINITION

    async def invoke(self, call: Call, input: ListTasksInput) -> QueryAttempt[TasksPage]:
        """Classify Graph task reads consistently with Go."""
        if not isinstance(input, ListTasksInput):
            return _attempt(
                "listTasks",
                _ReadFailure("defect", FailureKind.VALIDATION, "A To Do resource ID is required"),
                TasksPage(),
            )
        try:
            path = _list_path(input.list_id)
            records = await self.client._read_collection(call, path + "/tasks")
            tasks = tuple(_decode_task(record) for record in records)
        except _ReadFailure as result:
            return _attempt("listTasks", result, TasksPage())
        except (KeyError, TypeError, ValueError):
            return _attempt(
                "listTasks",
                _ReadFailure("invalidResponse", FailureKind.PROTOCOL, "Graph returned an invalid task"),
                TasksPage(),
            )
        return QueryAttempt.branch_result("listed", TasksPage(tasks), Receipt())


def _segment(identifier: str) -> str:
    if not isinstance(identifier, str) or not identifier.strip() or "\r" in identifier or "\n" in identifier:
        raise _ReadFailure("defect", FailureKind.VALIDATION, "A To Do resource ID is required")
    try:
        return quote(identifier, safe="$&+:=@")
    except UnicodeEncodeError as error:
        raise _ReadFailure(
            "defect", FailureKind.VALIDATION, "To Do resource ID is not valid Unicode"
        ) from error


def _list_path(list_id: str) -> str:
    return "/me/todo/lists/" + _segment(list_id)


def _task_path(list_id: str, task_id: str) -> str:
    return _list_path(list_id) + "/tasks/" + _segment(task_id)


def _text(record: dict[str, Any], name: str, *, required: bool = False) -> str:
    value = record.get(name)
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value):
        raise ValueError("invalid Graph resource field")
    return value


def _decode_list(record: dict[str, Any]) -> TaskList:
    return TaskList(_text(record, "id", required=True), _text(record, "displayName", required=True))


def _decode_task(record: dict[str, Any]) -> Task:
    return Task(
        _text(record, "id", required=True), _text(record, "title", required=True), _text(record, "status")
    )


def _decode_linked_resource(record: dict[str, Any]) -> LinkedResource:
    return LinkedResource(
        _text(record, "id", required=True),
        _text(record, "displayName", required=True),
        _text(record, "applicationName"),
        _text(record, "externalId"),
        _text(record, "webUrl"),
    )


def _check_secret_reflection(document: object, credential: Credentials) -> None:
    secrets = tuple(
        secret.reveal()
        for secret in (credential.access_token, credential.oauth_client_secret, credential.refresh_token)
        if secret.reveal()
    )
    pending: list[object] = [document]
    while pending:
        value = pending.pop()
        if isinstance(value, str) and any(secret in value for secret in secrets):
            raise ValueError("Graph reflected a credential")
        if isinstance(value, dict):
            pending.extend(value)
            pending.extend(value.values())
        if isinstance(value, (list, tuple)):
            pending.extend(value)


class GetTaskListOperation:
    """Read the resource selected by the getTaskList Query."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_TASK_LIST_DEFINITION

    async def invoke(self, call: Call, input: GetTaskListInput) -> QueryAttempt[TaskList]:
        """Return the decoded Graph resource or the matching failure branch."""
        if not isinstance(input, GetTaskListInput):
            return _attempt(
                "getTaskList",
                _ReadFailure("defect", FailureKind.VALIDATION, "A To Do resource ID is required"),
                TaskList(),
            )
        try:
            path = _list_path(input.list_id)
            result = await self.client._read_one(call, path, _decode_list)
        except _ReadFailure as failure:
            return _attempt("getTaskList", failure, TaskList())
        except (TypeError, ValueError):
            return _attempt(
                "getTaskList",
                _ReadFailure("invalidResponse", FailureKind.PROTOCOL, "Graph returned an invalid resource"),
                TaskList(),
            )
        return QueryAttempt.branch_result("retrieved", result, Receipt())


class GetTaskOperation:
    """Read the resource selected by the getTask Query."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_TASK_DEFINITION

    async def invoke(self, call: Call, input: GetTaskInput) -> QueryAttempt[Task]:
        """Return the decoded Graph resource or the matching failure branch."""
        if not isinstance(input, GetTaskInput):
            return _attempt(
                "getTask",
                _ReadFailure("defect", FailureKind.VALIDATION, "A To Do resource ID is required"),
                Task(),
            )
        try:
            path = _task_path(input.list_id, input.task_id)
            result = await self.client._read_one(call, path, _decode_task)
        except _ReadFailure as failure:
            return _attempt("getTask", failure, Task())
        except (TypeError, ValueError):
            return _attempt(
                "getTask",
                _ReadFailure("invalidResponse", FailureKind.PROTOCOL, "Graph returned an invalid resource"),
                Task(),
            )
        return QueryAttempt.branch_result("retrieved", result, Receipt())


class ListLinkedResourcesOperation:
    """Read the resource selected by the listLinkedResources Query."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_LINKED_RESOURCES_DEFINITION

    async def invoke(self, call: Call, input: ListLinkedResourcesInput) -> QueryAttempt[LinkedResourcesPage]:
        """Return the decoded Graph resource or the matching failure branch."""
        if not isinstance(input, ListLinkedResourcesInput):
            return _attempt(
                "listLinkedResources",
                _ReadFailure("defect", FailureKind.VALIDATION, "A To Do resource ID is required"),
                LinkedResourcesPage(),
            )
        try:
            path = _task_path(input.list_id, input.task_id) + "/linkedResources"
            records = await self.client._read_collection(call, path)
            result = LinkedResourcesPage(tuple(_decode_linked_resource(record) for record in records))
        except _ReadFailure as failure:
            return _attempt("listLinkedResources", failure, LinkedResourcesPage())
        except (TypeError, ValueError):
            return _attempt(
                "listLinkedResources",
                _ReadFailure("invalidResponse", FailureKind.PROTOCOL, "Graph returned an invalid resource"),
                LinkedResourcesPage(),
            )
        return QueryAttempt.branch_result("listed", result, Receipt())


class GetLinkedResourceOperation:
    """Read the resource selected by the getLinkedResource Query."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_LINKED_RESOURCE_DEFINITION

    async def invoke(self, call: Call, input: GetLinkedResourceInput) -> QueryAttempt[LinkedResource]:
        """Return the decoded Graph resource or the matching failure branch."""
        if not isinstance(input, GetLinkedResourceInput):
            return _attempt(
                "getLinkedResource",
                _ReadFailure("defect", FailureKind.VALIDATION, "A To Do resource ID is required"),
                LinkedResource(),
            )
        try:
            path = (
                _task_path(input.list_id, input.task_id) + "/linkedResources/" + _segment(input.resource_id)
            )
            result = await self.client._read_one(call, path, _decode_linked_resource)
        except _ReadFailure as failure:
            return _attempt("getLinkedResource", failure, LinkedResource())
        except (TypeError, ValueError):
            return _attempt(
                "getLinkedResource",
                _ReadFailure("invalidResponse", FailureKind.PROTOCOL, "Graph returned an invalid resource"),
                LinkedResource(),
            )
        return QueryAttempt.branch_result("retrieved", result, Receipt())
