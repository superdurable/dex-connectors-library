# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_PROJECT_DEFINITION, CREATE_TASK_DEFINITION, DELETE_TASK_DEFINITION, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_TASK_DEFINITION
from ..models import CreateProjectInput, CreateTaskInput, DeleteTaskInput, DeleteTaskOutput, GetProjectInput, GetTaskInput, ListProjectsInput, ListTasksInput, ProjectID, ProjectPage, ProjectSummary, TaskPage, TaskSummary, UpdateProjectInput, UpdateTaskInput

class Connection:

    __slots__ = ('_get_task', '_list_tasks', '_create_task', '_update_task', '_delete_task', '_list_projects', '_get_project', '_create_project', '_update_project', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_task: Query[GetTaskInput, TaskSummary],
        list_tasks: Query[ListTasksInput, TaskPage],
        create_task: Mutation[CreateTaskInput, TaskSummary],
        update_task: Mutation[UpdateTaskInput, TaskSummary],
        delete_task: Mutation[DeleteTaskInput, DeleteTaskOutput],
        list_projects: Query[ListProjectsInput, ProjectPage],
        get_project: Query[GetProjectInput, ProjectSummary],
        create_project: Mutation[CreateProjectInput, ProjectID],
        update_project: Mutation[UpdateProjectInput, ProjectID],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_task is None or list_tasks is None or create_task is None or update_task is None or delete_task is None or list_projects is None or get_project is None or create_project is None or update_project is None:
            raise ValueError("Teamwork.com connection provider and operations are required")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if create_task.definition().operation != CREATE_TASK_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if update_task.definition().operation != UPDATE_TASK_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if delete_task.definition().operation != DELETE_TASK_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if create_project.definition().operation != CREATE_PROJECT_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        if update_project.definition().operation != UPDATE_PROJECT_DEFINITION.operation:
            raise ValueError("Teamwork.com connection operation identity differs")
        self.reference = reference
        self._get_task = get_task
        self._list_tasks = list_tasks
        self._create_task = create_task
        self._update_task = update_task
        self._delete_task = delete_task
        self._list_projects = list_projects
        self._get_project = get_project
        self._create_project = create_project
        self._update_project = update_project
        self._client = client

    def get_task(self) -> Query[GetTaskInput, TaskSummary]:
        return self._get_task

    def list_tasks(self) -> Query[ListTasksInput, TaskPage]:
        return self._list_tasks

    def create_task(self) -> Mutation[CreateTaskInput, TaskSummary]:
        return self._create_task

    def update_task(self) -> Mutation[UpdateTaskInput, TaskSummary]:
        return self._update_task

    def delete_task(self) -> Mutation[DeleteTaskInput, DeleteTaskOutput]:
        return self._delete_task

    def list_projects(self) -> Query[ListProjectsInput, ProjectPage]:
        return self._list_projects

    def get_project(self) -> Query[GetProjectInput, ProjectSummary]:
        return self._get_project

    def create_project(self) -> Mutation[CreateProjectInput, ProjectID]:
        return self._create_project

    def update_project(self) -> Mutation[UpdateProjectInput, ProjectID]:
        return self._update_project

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "teamwork.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Teamwork.com connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.teamwork.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Teamwork.com client is required")
    return Connection(reference, client.get_task(), client.list_tasks(), client.create_task(), client.update_task(), client.delete_task(), client.list_projects(), client.get_project(), client.create_project(), client.update_project(), client)

setattr(new_connection, '__module__', 'dex_connectors.teamwork.connection')


def new_connection_with_operations(
    get_task: Query[GetTaskInput, TaskSummary],
    list_tasks: Query[ListTasksInput, TaskPage],
    create_task: Mutation[CreateTaskInput, TaskSummary],
    update_task: Mutation[UpdateTaskInput, TaskSummary],
    delete_task: Mutation[DeleteTaskInput, DeleteTaskOutput],
    list_projects: Query[ListProjectsInput, ProjectPage],
    get_project: Query[GetProjectInput, ProjectSummary],
    create_project: Mutation[CreateProjectInput, ProjectID],
    update_project: Mutation[UpdateProjectInput, ProjectID],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_task, list_tasks, create_task, update_task, delete_task, list_projects, get_project, create_project, update_project)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.teamwork.connection')


class CredentialMaterialError(ValueError):
    "Stored Teamwork.com credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Teamwork.com stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Teamwork.com stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Teamwork.com credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Teamwork.com credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Teamwork.com connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Teamwork.com project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Teamwork.com project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.teamwork.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Teamwork.com configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Teamwork.com configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Teamwork.com configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Teamwork.com configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Teamwork.com configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
