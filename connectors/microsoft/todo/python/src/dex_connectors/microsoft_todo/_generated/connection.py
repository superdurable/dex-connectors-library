# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, PROVIDER, GET_LINKED_RESOURCE_DEFINITION, GET_TASK_DEFINITION, GET_TASK_LIST_DEFINITION, LIST_LINKED_RESOURCES_DEFINITION, LIST_TASKS_DEFINITION, LIST_TASK_LISTS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import GetLinkedResourceInput, GetTaskInput, GetTaskListInput, LinkedResource, LinkedResourcesPage, ListLinkedResourcesInput, ListTaskListsInput, ListTasksInput, Task, TaskList, TaskListsPage, TasksPage

class Connection:

    __slots__ = ('_get_task_list', '_get_task', '_list_linked_resources', '_get_linked_resource', '_list_task_lists', '_list_tasks', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_task_list: Query[GetTaskListInput, TaskList],
        get_task: Query[GetTaskInput, Task],
        list_linked_resources: Query[ListLinkedResourcesInput, LinkedResourcesPage],
        get_linked_resource: Query[GetLinkedResourceInput, LinkedResource],
        list_task_lists: Query[ListTaskListsInput, TaskListsPage],
        list_tasks: Query[ListTasksInput, TasksPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != PROVIDER or get_task_list is None or get_task is None or list_linked_resources is None or get_linked_resource is None or list_task_lists is None or list_tasks is None:
            raise ValueError("Microsoft To Do connection provider and operations are required")
        if get_task_list.definition().operation != GET_TASK_LIST_DEFINITION.operation:
            raise ValueError("Microsoft To Do connection operation identity differs")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("Microsoft To Do connection operation identity differs")
        if list_linked_resources.definition().operation != LIST_LINKED_RESOURCES_DEFINITION.operation:
            raise ValueError("Microsoft To Do connection operation identity differs")
        if get_linked_resource.definition().operation != GET_LINKED_RESOURCE_DEFINITION.operation:
            raise ValueError("Microsoft To Do connection operation identity differs")
        if list_task_lists.definition().operation != LIST_TASK_LISTS_DEFINITION.operation:
            raise ValueError("Microsoft To Do connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("Microsoft To Do connection operation identity differs")
        self.reference = reference
        self._get_task_list = get_task_list
        self._get_task = get_task
        self._list_linked_resources = list_linked_resources
        self._get_linked_resource = get_linked_resource
        self._list_task_lists = list_task_lists
        self._list_tasks = list_tasks
        self._client = client

    def get_task_list(self) -> Query[GetTaskListInput, TaskList]:
        return self._get_task_list

    def get_task(self) -> Query[GetTaskInput, Task]:
        return self._get_task

    def list_linked_resources(self) -> Query[ListLinkedResourcesInput, LinkedResourcesPage]:
        return self._list_linked_resources

    def get_linked_resource(self) -> Query[GetLinkedResourceInput, LinkedResource]:
        return self._get_linked_resource

    def list_task_lists(self) -> Query[ListTaskListsInput, TaskListsPage]:
        return self._list_task_lists

    def list_tasks(self) -> Query[ListTasksInput, TasksPage]:
        return self._list_tasks

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "microsoft_todo.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Microsoft To Do connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.microsoft_todo.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Microsoft To Do client is required")
    return Connection(reference, client.get_task_list(), client.get_task(), client.list_linked_resources(), client.get_linked_resource(), client.list_task_lists(), client.list_tasks(), client)

setattr(new_connection, '__module__', 'dex_connectors.microsoft_todo.connection')


def new_connection_with_operations(
    get_task_list: Query[GetTaskListInput, TaskList],
    get_task: Query[GetTaskInput, Task],
    list_linked_resources: Query[ListLinkedResourcesInput, LinkedResourcesPage],
    get_linked_resource: Query[GetLinkedResourceInput, LinkedResource],
    list_task_lists: Query[ListTaskListsInput, TaskListsPage],
    list_tasks: Query[ListTasksInput, TasksPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_task_list, get_task, list_linked_resources, get_linked_resource, list_task_lists, list_tasks)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.microsoft_todo.connection')


class CredentialMaterialError(ValueError):
    "Stored Microsoft To Do credential material fails the connector credential checks, so no retry can succeed."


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


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Microsoft To Do stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Microsoft To Do stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Microsoft To Do credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Microsoft To Do credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Microsoft To Do credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Microsoft To Do credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Microsoft To Do credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Microsoft To Do credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Microsoft To Do credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Microsoft To Do credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Microsoft To Do", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Microsoft To Do connection requires loaded project configuration")
    reference = ConnectionRef(PROVIDER, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Microsoft To Do project connection is missing or duplicated")
    if matching[0].provider != PROVIDER:
        raise ValueError("Microsoft To Do project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.microsoft_todo.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"maxResponseBytes"}:
        raise ValueError("Microsoft To Do configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Microsoft To Do configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
