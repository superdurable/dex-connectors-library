# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Basecamp transport with renewable OAuth credential resolution."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import httpx
from dex_connectors.sdk import Call, CredentialProvider, ReauthorizationRequiredError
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

if TYPE_CHECKING:
    from dex_connectors.sdk import Mutation, Query

    from . import models
    from .operations import ListAccountsOperation


@dataclass(frozen=True, slots=True)
class Exchange:
    """One bounded HTTP response or local failure classification."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


class Client:
    """Resolve Basecamp OAuth credentials per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Basecamp configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes < 1:
            raise ValueError("Basecamp request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.api_base_url = validate_base_url(config.api_base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def list_accounts(self) -> ListAccountsOperation:
        """Bind the account page Query."""
        from .operations import ListAccountsOperation

        return ListAccountsOperation(self)

    def list_projects(self) -> Query[models.ListProjectsInput, models.ProjectsPage]:
        """Bind the listProjects Query to the configured account API."""
        from . import resource_queries

        return resource_queries.list_projects(self)

    def get_project(self) -> Query[models.GetProjectInput, models.Project]:
        """Bind the getProject Query to the configured account API."""
        from . import resource_queries

        return resource_queries.get_project(self)

    def list_todos(self) -> Query[models.ListTodosInput, models.TodosPage]:
        """Bind the listTodos Query to the configured account API."""
        from . import resource_queries

        return resource_queries.list_todos(self)

    def get_todo(self) -> Query[models.GetTodoInput, models.Todo]:
        """Bind the getTodo Query to the configured account API."""
        from . import resource_queries

        return resource_queries.get_todo(self)

    def list_people(self) -> Query[models.ListPeopleInput, models.PeoplePage]:
        """Bind the listPeople Query to the configured account API."""
        from . import resource_queries

        return resource_queries.list_people(self)

    def list_project_people(self) -> Query[models.ListProjectPeopleInput, models.PeoplePage]:
        """Bind the listProjectPeople Query to the configured account API."""
        from . import resource_queries

        return resource_queries.list_project_people(self)

    def get_person(self) -> Query[models.GetPersonInput, models.Person]:
        """Bind the getPerson Query to the configured account API."""
        from . import resource_queries

        return resource_queries.get_person(self)

    def list_todo_lists(self) -> Query[models.ListTodoListsInput, models.TodoListsPage]:
        """Bind the listTodoLists Query to the configured account API."""
        from . import resource_queries

        return resource_queries.list_todo_lists(self)

    def get_todo_list(self) -> Query[models.GetTodoListInput, models.TodoList]:
        """Bind the getTodoList Query to the configured account API."""
        from . import resource_queries

        return resource_queries.get_todo_list(self)

    def list_messages(self) -> Query[models.ListMessagesInput, models.MessagesPage]:
        """Bind the listMessages Query to the configured account API."""
        from . import resource_queries

        return resource_queries.list_messages(self)

    def get_message(self) -> Query[models.GetMessageInput, models.Message]:
        """Bind the getMessage Query to the configured account API."""
        from . import resource_queries

        return resource_queries.get_message(self)

    def list_schedule_entries(self) -> Query[models.ListScheduleEntriesInput, models.ScheduleEntriesPage]:
        """Bind the listScheduleEntries Query to the configured account API."""
        from . import resource_queries

        return resource_queries.list_schedule_entries(self)

    def get_schedule_entry(self) -> Query[models.GetScheduleEntryInput, models.ScheduleEntry]:
        """Bind the getScheduleEntry Query to the configured account API."""
        from . import resource_queries

        return resource_queries.get_schedule_entry(self)

    def archive_project(self) -> Mutation[models.GetProjectInput, models.ProjectActionResult]:
        """Bind the archiveProject account Mutation."""
        from . import resource_actions

        return resource_actions.archive_project(self)

    def unarchive_project(self) -> Mutation[models.GetProjectInput, models.ProjectActionResult]:
        """Bind the unarchiveProject account Mutation."""
        from . import resource_actions

        return resource_actions.unarchive_project(self)

    def trash_project(self) -> Mutation[models.GetProjectInput, models.ProjectActionResult]:
        """Bind the trashProject account Mutation."""
        from . import resource_actions

        return resource_actions.trash_project(self)

    def pin_message(self) -> Mutation[models.GetMessageInput, models.MessageActionResult]:
        """Bind the pinMessage account Mutation."""
        from . import resource_actions

        return resource_actions.pin_message(self)

    def unpin_message(self) -> Mutation[models.GetMessageInput, models.MessageActionResult]:
        """Bind the unpinMessage account Mutation."""
        from . import resource_actions

        return resource_actions.unpin_message(self)

    def trash_message(self) -> Mutation[models.GetMessageInput, models.MessageActionResult]:
        """Bind the trashMessage account Mutation."""
        from . import resource_actions

        return resource_actions.trash_message(self)

    def complete_todo(self) -> Mutation[models.GetTodoInput, models.TodoActionResult]:
        """Bind the completeTodo account Mutation."""
        from . import resource_actions

        return resource_actions.complete_todo(self)

    def uncomplete_todo(self) -> Mutation[models.GetTodoInput, models.TodoActionResult]:
        """Bind the uncompleteTodo account Mutation."""
        from . import resource_actions

        return resource_actions.uncomplete_todo(self)

    def trash_todo(self) -> Mutation[models.GetTodoInput, models.TodoActionResult]:
        """Bind the trashTodo account Mutation."""
        from . import resource_actions

        return resource_actions.trash_todo(self)

    def trash_todo_list(self) -> Mutation[models.GetTodoListInput, models.TodoListActionResult]:
        """Bind the trashTodoList account Mutation."""
        from . import resource_actions

        return resource_actions.trash_todo_list(self)

    def trash_schedule_entry(
        self,
    ) -> Mutation[models.GetScheduleEntryInput, models.ScheduleEntryActionResult]:
        """Bind the trashScheduleEntry account Mutation."""
        from . import resource_actions

        return resource_actions.trash_schedule_entry(self)

    def reposition_todo(self) -> Mutation[models.RepositionTodoInput, models.TodoActionResult]:
        """Bind the repositionTodo account Mutation."""
        from . import resource_actions

        return resource_actions.reposition_todo(self)

    def reposition_todo_list(self) -> Mutation[models.RepositionTodoListInput, models.TodoListActionResult]:
        """Bind the repositionTodoList account Mutation."""
        from . import resource_actions

        return resource_actions.reposition_todo_list(self)

    def update_project(self) -> Mutation[models.UpdateProjectInput, models.Project]:
        """Bind the updateProject account Mutation."""
        from . import resource_changes

        return resource_changes.update_project(self)

    def update_todo_list(self) -> Mutation[models.UpdateTodoListInput, models.TodoList]:
        """Bind the updateTodoList account Mutation."""
        from . import resource_changes

        return resource_changes.update_todo_list(self)

    def update_message(self) -> Mutation[models.UpdateMessageInput, models.Message]:
        """Bind the updateMessage account Mutation."""
        from . import resource_changes

        return resource_changes.update_message(self)

    def publish_message(self) -> Mutation[models.GetMessageInput, models.Message]:
        """Bind the publishMessage account Mutation."""
        from . import resource_changes

        return resource_changes.publish_message(self)

    def grant_project_access(
        self,
    ) -> Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]:
        """Bind the grantProjectAccess account Mutation."""
        from . import resource_changes

        return resource_changes.grant_project_access(self)

    def revoke_project_access(
        self,
    ) -> Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]:
        """Bind the revokeProjectAccess account Mutation."""
        from . import resource_changes

        return resource_changes.revoke_project_access(self)

    def update_todo(self) -> Mutation[models.UpdateTodoInput, models.Todo]:
        """Bind the updateTodo account Mutation."""
        from . import resource_changes

        return resource_changes.update_todo(self)

    def update_schedule_entry(self) -> Mutation[models.UpdateScheduleEntryInput, models.ScheduleEntry]:
        """Bind the updateScheduleEntry account Mutation."""
        from . import resource_changes

        return resource_changes.update_schedule_entry(self)

    def create_project(self) -> Mutation[models.CreateProjectInput, models.Project]:
        """Bind the createProject account Mutation."""
        from . import creations

        return creations.create_project(self)

    def create_todo_list(self) -> Mutation[models.CreateTodoListInput, models.TodoList]:
        """Bind the createTodoList account Mutation."""
        from . import creations

        return creations.create_todo_list(self)

    def create_todo(self) -> Mutation[models.CreateTodoInput, models.Todo]:
        """Bind the createTodo account Mutation."""
        from . import creations

        return creations.create_todo(self)

    def create_message(self) -> Mutation[models.CreateMessageInput, models.Message]:
        """Bind the createMessage account Mutation."""
        from . import creations

        return creations.create_message(self)

    def create_schedule_entry(self) -> Mutation[models.CreateScheduleEntryInput, models.ScheduleEntry]:
        """Bind the createScheduleEntry account Mutation."""
        from . import creations

        return creations.create_schedule_entry(self)

    def enroll_person(self) -> Mutation[models.EnrollPersonInput, models.EnrollmentResult]:
        """Bind the enrollPerson account Mutation."""
        from . import creations

        return creations.enroll_person(self)

    async def aclose(self) -> None:
        """Close the transport after Worker shutdown."""
        await self.http_client.aclose()

    async def get(self, call: Call, path: str) -> Exchange:
        """Send one GET without returning provider error text or tokens."""
        if not path.startswith("/"):
            raise ValueError("Basecamp request path must begin with a slash")
        return await self._send_request(call, "GET", self.base_url + path)

    async def get_account_resource(self, call: Call, path: str) -> Exchange:
        """Read a resource below the configured account API origin."""
        if not path.startswith("/"):
            raise ValueError("Basecamp request path must begin with a slash")
        return await self._send_request(call, "GET", self.api_base_url + path)

    async def change_account_resource(
        self, call: Call, method: str, path: str, body: Mapping[str, object] | None
    ) -> Exchange:
        """Send one account mutation with credentials resolved for this attempt."""
        if not path.startswith("/"):
            raise ValueError("Basecamp request path must begin with a slash")
        return await self._send_request(call, method, self.api_base_url + path, body)

    async def _send_request(
        self,
        call: Call,
        method: str,
        url: str,
        payload: Mapping[str, object] | None = None,
        receive_retry_after: Callable[[float], None] | None = None,
    ) -> Exchange:
        try:
            credentials = await self.credentials.resolve(call)
        except ReauthorizationRequiredError:
            return Exchange(error="credential")
        except (ValueError, LookupError, OSError):
            return Exchange(error="refresh")
        token = credentials.access_token.reveal()
        if not is_header_safe_credential(token) or (
            method != "GET"
            and (
                not credentials.oauth_client_id
                or not credentials.oauth_client_secret.reveal()
                or not credentials.refresh_token.reveal()
            )
        ):
            return Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                url,
                json=payload,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Bearer " + token,
                    "User-Agent": "Dex Connector (support@superdurable.io)",
                },
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if receive_retry_after is not None:
                receive_retry_after(retry_after)
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                read_error = ""
            except BodyTooLargeError:
                body, read_error = b"", "too_large"
            except ProviderTransportError:
                body, read_error = b"", "read"
            if token.encode() in body:
                return Exchange(response.status_code, b"", retry_after, "credential")
            return Exchange(response.status_code, body, retry_after, read_error)
        finally:
            await response.aclose()
