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
from .definitions import CONNECTOR_ID, GET_MESSAGE_DEFINITION, GET_PERSON_DEFINITION, GET_PROJECT_DEFINITION, GET_SCHEDULE_ENTRY_DEFINITION, GET_TODO_DEFINITION, GET_TODO_LIST_DEFINITION, LIST_ACCOUNTS_DEFINITION, LIST_MESSAGES_DEFINITION, LIST_PEOPLE_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_PEOPLE_DEFINITION, LIST_SCHEDULE_ENTRIES_DEFINITION, LIST_TODOS_DEFINITION, LIST_TODO_LISTS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AccountsPage, GetMessageInput, GetPersonInput, GetProjectInput, GetScheduleEntryInput, GetTodoInput, GetTodoListInput, ListAccountsInput, ListMessagesInput, ListPeopleInput, ListProjectPeopleInput, ListProjectsInput, ListScheduleEntriesInput, ListTodoListsInput, ListTodosInput, Message, MessagesPage, PeoplePage, Person, Project, ProjectsPage, ScheduleEntriesPage, ScheduleEntry, Todo, TodoList, TodoListsPage, TodosPage

class Connection:

    __slots__ = ('_list_accounts', '_list_projects', '_get_project', '_list_schedule_entries', '_get_schedule_entry', '_list_messages', '_get_message', '_list_people', '_list_project_people', '_get_person', '_list_todo_lists', '_get_todo_list', '_list_todos', '_get_todo', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_accounts: Query[ListAccountsInput, AccountsPage],
        list_projects: Query[ListProjectsInput, ProjectsPage],
        get_project: Query[GetProjectInput, Project],
        list_schedule_entries: Query[ListScheduleEntriesInput, ScheduleEntriesPage],
        get_schedule_entry: Query[GetScheduleEntryInput, ScheduleEntry],
        list_messages: Query[ListMessagesInput, MessagesPage],
        get_message: Query[GetMessageInput, Message],
        list_people: Query[ListPeopleInput, PeoplePage],
        list_project_people: Query[ListProjectPeopleInput, PeoplePage],
        get_person: Query[GetPersonInput, Person],
        list_todo_lists: Query[ListTodoListsInput, TodoListsPage],
        get_todo_list: Query[GetTodoListInput, TodoList],
        list_todos: Query[ListTodosInput, TodosPage],
        get_todo: Query[GetTodoInput, Todo],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_accounts is None or list_projects is None or get_project is None or list_schedule_entries is None or get_schedule_entry is None or list_messages is None or get_message is None or list_people is None or list_project_people is None or get_person is None or list_todo_lists is None or get_todo_list is None or list_todos is None or get_todo is None:
            raise ValueError("Basecamp connection provider and operations are required")
        if list_accounts.definition().operation != LIST_ACCOUNTS_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if list_schedule_entries.definition().operation != LIST_SCHEDULE_ENTRIES_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if get_schedule_entry.definition().operation != GET_SCHEDULE_ENTRY_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if list_messages.definition().operation != LIST_MESSAGES_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if get_message.definition().operation != GET_MESSAGE_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if list_people.definition().operation != LIST_PEOPLE_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if list_project_people.definition().operation != LIST_PROJECT_PEOPLE_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if get_person.definition().operation != GET_PERSON_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if list_todo_lists.definition().operation != LIST_TODO_LISTS_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if get_todo_list.definition().operation != GET_TODO_LIST_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if list_todos.definition().operation != LIST_TODOS_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        if get_todo.definition().operation != GET_TODO_DEFINITION.operation:
            raise ValueError("Basecamp connection operation identity differs")
        self.reference = reference
        self._list_accounts = list_accounts
        self._list_projects = list_projects
        self._get_project = get_project
        self._list_schedule_entries = list_schedule_entries
        self._get_schedule_entry = get_schedule_entry
        self._list_messages = list_messages
        self._get_message = get_message
        self._list_people = list_people
        self._list_project_people = list_project_people
        self._get_person = get_person
        self._list_todo_lists = list_todo_lists
        self._get_todo_list = get_todo_list
        self._list_todos = list_todos
        self._get_todo = get_todo
        self._client = client

    def list_accounts(self) -> Query[ListAccountsInput, AccountsPage]:
        return self._list_accounts

    def list_projects(self) -> Query[ListProjectsInput, ProjectsPage]:
        return self._list_projects

    def get_project(self) -> Query[GetProjectInput, Project]:
        return self._get_project

    def list_schedule_entries(self) -> Query[ListScheduleEntriesInput, ScheduleEntriesPage]:
        return self._list_schedule_entries

    def get_schedule_entry(self) -> Query[GetScheduleEntryInput, ScheduleEntry]:
        return self._get_schedule_entry

    def list_messages(self) -> Query[ListMessagesInput, MessagesPage]:
        return self._list_messages

    def get_message(self) -> Query[GetMessageInput, Message]:
        return self._get_message

    def list_people(self) -> Query[ListPeopleInput, PeoplePage]:
        return self._list_people

    def list_project_people(self) -> Query[ListProjectPeopleInput, PeoplePage]:
        return self._list_project_people

    def get_person(self) -> Query[GetPersonInput, Person]:
        return self._get_person

    def list_todo_lists(self) -> Query[ListTodoListsInput, TodoListsPage]:
        return self._list_todo_lists

    def get_todo_list(self) -> Query[GetTodoListInput, TodoList]:
        return self._get_todo_list

    def list_todos(self) -> Query[ListTodosInput, TodosPage]:
        return self._list_todos

    def get_todo(self) -> Query[GetTodoInput, Todo]:
        return self._get_todo

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "basecamp.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Basecamp connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.basecamp.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Basecamp client is required")
    return Connection(reference, client.list_accounts(), client.list_projects(), client.get_project(), client.list_schedule_entries(), client.get_schedule_entry(), client.list_messages(), client.get_message(), client.list_people(), client.list_project_people(), client.get_person(), client.list_todo_lists(), client.get_todo_list(), client.list_todos(), client.get_todo(), client)

setattr(new_connection, '__module__', 'dex_connectors.basecamp.connection')


def new_connection_with_operations(
    list_accounts: Query[ListAccountsInput, AccountsPage],
    list_projects: Query[ListProjectsInput, ProjectsPage],
    get_project: Query[GetProjectInput, Project],
    list_schedule_entries: Query[ListScheduleEntriesInput, ScheduleEntriesPage],
    get_schedule_entry: Query[GetScheduleEntryInput, ScheduleEntry],
    list_messages: Query[ListMessagesInput, MessagesPage],
    get_message: Query[GetMessageInput, Message],
    list_people: Query[ListPeopleInput, PeoplePage],
    list_project_people: Query[ListProjectPeopleInput, PeoplePage],
    get_person: Query[GetPersonInput, Person],
    list_todo_lists: Query[ListTodoListsInput, TodoListsPage],
    get_todo_list: Query[GetTodoListInput, TodoList],
    list_todos: Query[ListTodosInput, TodosPage],
    get_todo: Query[GetTodoInput, Todo],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_accounts, list_projects, get_project, list_schedule_entries, get_schedule_entry, list_messages, get_message, list_people, list_project_people, get_person, list_todo_lists, get_todo_list, list_todos, get_todo)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.basecamp.connection')


class CredentialMaterialError(ValueError):
    "Stored Basecamp credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Basecamp stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Basecamp stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Basecamp credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Basecamp credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Basecamp credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Basecamp credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Basecamp credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Basecamp credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Basecamp credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Basecamp credential refresh_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Basecamp", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Basecamp connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Basecamp project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Basecamp project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.basecamp.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "apiBaseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Basecamp configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Basecamp configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "apiBaseUrl" in value:
        api_base_url = value["apiBaseUrl"]
        if not (isinstance(api_base_url, str)):
            raise ValueError("Basecamp configuration apiBaseUrl has an invalid type")
        config_arguments['api_base_url'] = api_base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Basecamp configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Basecamp configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
