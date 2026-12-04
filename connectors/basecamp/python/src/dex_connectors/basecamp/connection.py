# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Named Basecamp connections with optional application-supplied resource operations."""

from typing import TypeVar

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, MutationDefinition, Query, QueryDefinition
from dex_connectors.sdk.projectconfig import LoadedProject

from . import models
from ._generated import connection as generated
from ._generated import definitions
from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


def _check_query(
    query: Query[_Input, _Output] | None, definition: QueryDefinition
) -> Query[_Input, _Output] | None:
    if query is not None and query.definition().operation != definition.operation:
        raise ValueError(f"Basecamp connection requires {definition.operation.operation_id}")
    return query


def _bound(query: Query[_Input, _Output] | None, operation: str) -> Query[_Input, _Output]:
    if query is None:
        raise ValueError(f"Basecamp {operation} is not bound to this connection")
    return query


def _check_mutation(
    mutation: Mutation[_Input, _Output] | None, definition: MutationDefinition
) -> Mutation[_Input, _Output] | None:
    if mutation is not None and mutation.definition().operation != definition.operation:
        raise ValueError(f"Basecamp connection requires {definition.operation.operation_id}")
    return mutation


class Connection:
    """Bind account discovery and the resource reads supplied by the application."""

    def __init__(
        self,
        reference: ConnectionRef,
        list_accounts: Query[models.ListAccountsInput, models.AccountsPage],
        client: Client | None = None,
        *,
        list_projects: Query[models.ListProjectsInput, models.ProjectsPage] | None = None,
        get_project: Query[models.GetProjectInput, models.Project] | None = None,
        list_todos: Query[models.ListTodosInput, models.TodosPage] | None = None,
        get_todo: Query[models.GetTodoInput, models.Todo] | None = None,
        list_people: Query[models.ListPeopleInput, models.PeoplePage] | None = None,
        list_project_people: Query[models.ListProjectPeopleInput, models.PeoplePage] | None = None,
        get_person: Query[models.GetPersonInput, models.Person] | None = None,
        list_todo_lists: Query[models.ListTodoListsInput, models.TodoListsPage] | None = None,
        get_todo_list: Query[models.GetTodoListInput, models.TodoList] | None = None,
        list_messages: Query[models.ListMessagesInput, models.MessagesPage] | None = None,
        get_message: Query[models.GetMessageInput, models.Message] | None = None,
        list_schedule_entries: Query[models.ListScheduleEntriesInput, models.ScheduleEntriesPage]
        | None = None,
        get_schedule_entry: Query[models.GetScheduleEntryInput, models.ScheduleEntry] | None = None,
        create_project: Mutation[models.CreateProjectInput, models.Project] | None = None,
        create_todo_list: Mutation[models.CreateTodoListInput, models.TodoList] | None = None,
        create_todo: Mutation[models.CreateTodoInput, models.Todo] | None = None,
        create_message: Mutation[models.CreateMessageInput, models.Message] | None = None,
        create_schedule_entry: Mutation[models.CreateScheduleEntryInput, models.ScheduleEntry] | None = None,
        enroll_person: Mutation[models.EnrollPersonInput, models.EnrollmentResult] | None = None,
        update_todo: Mutation[models.UpdateTodoInput, models.Todo] | None = None,
        update_schedule_entry: Mutation[models.UpdateScheduleEntryInput, models.ScheduleEntry] | None = None,
        update_project: Mutation[models.UpdateProjectInput, models.Project] | None = None,
        update_todo_list: Mutation[models.UpdateTodoListInput, models.TodoList] | None = None,
        update_message: Mutation[models.UpdateMessageInput, models.Message] | None = None,
        publish_message: Mutation[models.GetMessageInput, models.Message] | None = None,
        grant_project_access: Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]
        | None = None,
        revoke_project_access: Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]
        | None = None,
        archive_project: Mutation[models.GetProjectInput, models.ProjectActionResult] | None = None,
        unarchive_project: Mutation[models.GetProjectInput, models.ProjectActionResult] | None = None,
        trash_project: Mutation[models.GetProjectInput, models.ProjectActionResult] | None = None,
        pin_message: Mutation[models.GetMessageInput, models.MessageActionResult] | None = None,
        unpin_message: Mutation[models.GetMessageInput, models.MessageActionResult] | None = None,
        trash_message: Mutation[models.GetMessageInput, models.MessageActionResult] | None = None,
        complete_todo: Mutation[models.GetTodoInput, models.TodoActionResult] | None = None,
        uncomplete_todo: Mutation[models.GetTodoInput, models.TodoActionResult] | None = None,
        trash_todo: Mutation[models.GetTodoInput, models.TodoActionResult] | None = None,
        trash_todo_list: Mutation[models.GetTodoListInput, models.TodoListActionResult] | None = None,
        trash_schedule_entry: Mutation[models.GetScheduleEntryInput, models.ScheduleEntryActionResult]
        | None = None,
        reposition_todo: Mutation[models.RepositionTodoInput, models.TodoActionResult] | None = None,
        reposition_todo_list: Mutation[models.RepositionTodoListInput, models.TodoListActionResult]
        | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != "basecamp":
            raise ValueError("Basecamp connection requires the basecamp provider")
        self.reference = reference
        self._client = client
        self._list_accounts = _bound(
            _check_query(list_accounts, definitions.LIST_ACCOUNTS_DEFINITION), "listAccounts"
        )
        self._list_projects = _check_query(list_projects, definitions.LIST_PROJECTS_DEFINITION)
        self._get_project = _check_query(get_project, definitions.GET_PROJECT_DEFINITION)
        self._list_todos = _check_query(list_todos, definitions.LIST_TODOS_DEFINITION)
        self._get_todo = _check_query(get_todo, definitions.GET_TODO_DEFINITION)
        self._list_people = _check_query(list_people, definitions.LIST_PEOPLE_DEFINITION)
        self._list_project_people = _check_query(
            list_project_people, definitions.LIST_PROJECT_PEOPLE_DEFINITION
        )
        self._get_person = _check_query(get_person, definitions.GET_PERSON_DEFINITION)
        self._list_todo_lists = _check_query(list_todo_lists, definitions.LIST_TODO_LISTS_DEFINITION)
        self._get_todo_list = _check_query(get_todo_list, definitions.GET_TODO_LIST_DEFINITION)
        self._list_messages = _check_query(list_messages, definitions.LIST_MESSAGES_DEFINITION)
        self._get_message = _check_query(get_message, definitions.GET_MESSAGE_DEFINITION)
        self._list_schedule_entries = _check_query(
            list_schedule_entries, definitions.LIST_SCHEDULE_ENTRIES_DEFINITION
        )
        self._get_schedule_entry = _check_query(get_schedule_entry, definitions.GET_SCHEDULE_ENTRY_DEFINITION)
        self._create_project = _check_mutation(create_project, definitions.CREATE_PROJECT_DEFINITION)
        self._create_todo_list = _check_mutation(create_todo_list, definitions.CREATE_TODO_LIST_DEFINITION)
        self._create_todo = _check_mutation(create_todo, definitions.CREATE_TODO_DEFINITION)
        self._create_message = _check_mutation(create_message, definitions.CREATE_MESSAGE_DEFINITION)
        self._create_schedule_entry = _check_mutation(
            create_schedule_entry, definitions.CREATE_SCHEDULE_ENTRY_DEFINITION
        )
        self._enroll_person = _check_mutation(enroll_person, definitions.ENROLL_PERSON_DEFINITION)
        self._update_todo = _check_mutation(update_todo, definitions.UPDATE_TODO_DEFINITION)
        self._update_schedule_entry = _check_mutation(
            update_schedule_entry, definitions.UPDATE_SCHEDULE_ENTRY_DEFINITION
        )
        self._update_project = _check_mutation(update_project, definitions.UPDATE_PROJECT_DEFINITION)
        self._update_todo_list = _check_mutation(update_todo_list, definitions.UPDATE_TODO_LIST_DEFINITION)
        self._update_message = _check_mutation(update_message, definitions.UPDATE_MESSAGE_DEFINITION)
        self._publish_message = _check_mutation(publish_message, definitions.PUBLISH_MESSAGE_DEFINITION)
        self._grant_project_access = _check_mutation(
            grant_project_access, definitions.GRANT_PROJECT_ACCESS_DEFINITION
        )
        self._revoke_project_access = _check_mutation(
            revoke_project_access, definitions.REVOKE_PROJECT_ACCESS_DEFINITION
        )
        self._archive_project = _check_mutation(archive_project, definitions.ARCHIVE_PROJECT_DEFINITION)
        self._unarchive_project = _check_mutation(unarchive_project, definitions.UNARCHIVE_PROJECT_DEFINITION)
        self._trash_project = _check_mutation(trash_project, definitions.TRASH_PROJECT_DEFINITION)
        self._pin_message = _check_mutation(pin_message, definitions.PIN_MESSAGE_DEFINITION)
        self._unpin_message = _check_mutation(unpin_message, definitions.UNPIN_MESSAGE_DEFINITION)
        self._trash_message = _check_mutation(trash_message, definitions.TRASH_MESSAGE_DEFINITION)
        self._complete_todo = _check_mutation(complete_todo, definitions.COMPLETE_TODO_DEFINITION)
        self._uncomplete_todo = _check_mutation(uncomplete_todo, definitions.UNCOMPLETE_TODO_DEFINITION)
        self._trash_todo = _check_mutation(trash_todo, definitions.TRASH_TODO_DEFINITION)
        self._trash_todo_list = _check_mutation(trash_todo_list, definitions.TRASH_TODO_LIST_DEFINITION)
        self._trash_schedule_entry = _check_mutation(
            trash_schedule_entry, definitions.TRASH_SCHEDULE_ENTRY_DEFINITION
        )
        self._reposition_todo = _check_mutation(reposition_todo, definitions.REPOSITION_TODO_DEFINITION)
        self._reposition_todo_list = _check_mutation(
            reposition_todo_list, definitions.REPOSITION_TODO_LIST_DEFINITION
        )

    def list_accounts(self) -> Query[models.ListAccountsInput, models.AccountsPage]:
        """Return the account discovery Query."""
        return self._list_accounts

    def list_projects(self) -> Query[models.ListProjectsInput, models.ProjectsPage]:
        """Return the bound listProjects Query, or raise ValueError when omitted."""
        return _bound(self._list_projects, "listProjects")

    def get_project(self) -> Query[models.GetProjectInput, models.Project]:
        """Return the bound getProject Query, or raise ValueError when omitted."""
        return _bound(self._get_project, "getProject")

    def list_todos(self) -> Query[models.ListTodosInput, models.TodosPage]:
        """Return the bound listTodos Query, or raise ValueError when omitted."""
        return _bound(self._list_todos, "listTodos")

    def get_todo(self) -> Query[models.GetTodoInput, models.Todo]:
        """Return the bound getTodo Query, or raise ValueError when omitted."""
        return _bound(self._get_todo, "getTodo")

    def list_people(self) -> Query[models.ListPeopleInput, models.PeoplePage]:
        """Return the bound listPeople Query, or raise ValueError when omitted."""
        return _bound(self._list_people, "listPeople")

    def list_project_people(self) -> Query[models.ListProjectPeopleInput, models.PeoplePage]:
        """Return the bound listProjectPeople Query, or raise ValueError when omitted."""
        return _bound(self._list_project_people, "listProjectPeople")

    def get_person(self) -> Query[models.GetPersonInput, models.Person]:
        """Return the bound getPerson Query, or raise ValueError when omitted."""
        return _bound(self._get_person, "getPerson")

    def list_todo_lists(self) -> Query[models.ListTodoListsInput, models.TodoListsPage]:
        """Return the bound listTodoLists Query, or raise ValueError when omitted."""
        return _bound(self._list_todo_lists, "listTodoLists")

    def get_todo_list(self) -> Query[models.GetTodoListInput, models.TodoList]:
        """Return the bound getTodoList Query, or raise ValueError when omitted."""
        return _bound(self._get_todo_list, "getTodoList")

    def list_messages(self) -> Query[models.ListMessagesInput, models.MessagesPage]:
        """Return the bound listMessages Query, or raise ValueError when omitted."""
        return _bound(self._list_messages, "listMessages")

    def get_message(self) -> Query[models.GetMessageInput, models.Message]:
        """Return the bound getMessage Query, or raise ValueError when omitted."""
        return _bound(self._get_message, "getMessage")

    def list_schedule_entries(self) -> Query[models.ListScheduleEntriesInput, models.ScheduleEntriesPage]:
        """Return the bound listScheduleEntries Query, or raise ValueError when omitted."""
        return _bound(self._list_schedule_entries, "listScheduleEntries")

    def get_schedule_entry(self) -> Query[models.GetScheduleEntryInput, models.ScheduleEntry]:
        """Return the bound getScheduleEntry Query, or raise ValueError when omitted."""
        return _bound(self._get_schedule_entry, "getScheduleEntry")

    def archive_project(self) -> Mutation[models.GetProjectInput, models.ProjectActionResult]:
        """Return the bound archiveProject Mutation, raising ValueError when omitted."""
        if self._archive_project is None:
            raise ValueError("Basecamp archiveProject is not bound to this connection")
        return self._archive_project

    def unarchive_project(self) -> Mutation[models.GetProjectInput, models.ProjectActionResult]:
        """Return the bound unarchiveProject Mutation, raising ValueError when omitted."""
        if self._unarchive_project is None:
            raise ValueError("Basecamp unarchiveProject is not bound to this connection")
        return self._unarchive_project

    def trash_project(self) -> Mutation[models.GetProjectInput, models.ProjectActionResult]:
        """Return the bound trashProject Mutation, raising ValueError when omitted."""
        if self._trash_project is None:
            raise ValueError("Basecamp trashProject is not bound to this connection")
        return self._trash_project

    def pin_message(self) -> Mutation[models.GetMessageInput, models.MessageActionResult]:
        """Return the bound pinMessage Mutation, raising ValueError when omitted."""
        if self._pin_message is None:
            raise ValueError("Basecamp pinMessage is not bound to this connection")
        return self._pin_message

    def unpin_message(self) -> Mutation[models.GetMessageInput, models.MessageActionResult]:
        """Return the bound unpinMessage Mutation, raising ValueError when omitted."""
        if self._unpin_message is None:
            raise ValueError("Basecamp unpinMessage is not bound to this connection")
        return self._unpin_message

    def trash_message(self) -> Mutation[models.GetMessageInput, models.MessageActionResult]:
        """Return the bound trashMessage Mutation, raising ValueError when omitted."""
        if self._trash_message is None:
            raise ValueError("Basecamp trashMessage is not bound to this connection")
        return self._trash_message

    def complete_todo(self) -> Mutation[models.GetTodoInput, models.TodoActionResult]:
        """Return the bound completeTodo Mutation, raising ValueError when omitted."""
        if self._complete_todo is None:
            raise ValueError("Basecamp completeTodo is not bound to this connection")
        return self._complete_todo

    def uncomplete_todo(self) -> Mutation[models.GetTodoInput, models.TodoActionResult]:
        """Return the bound uncompleteTodo Mutation, raising ValueError when omitted."""
        if self._uncomplete_todo is None:
            raise ValueError("Basecamp uncompleteTodo is not bound to this connection")
        return self._uncomplete_todo

    def trash_todo(self) -> Mutation[models.GetTodoInput, models.TodoActionResult]:
        """Return the bound trashTodo Mutation, raising ValueError when omitted."""
        if self._trash_todo is None:
            raise ValueError("Basecamp trashTodo is not bound to this connection")
        return self._trash_todo

    def trash_todo_list(self) -> Mutation[models.GetTodoListInput, models.TodoListActionResult]:
        """Return the bound trashTodoList Mutation, raising ValueError when omitted."""
        if self._trash_todo_list is None:
            raise ValueError("Basecamp trashTodoList is not bound to this connection")
        return self._trash_todo_list

    def trash_schedule_entry(
        self,
    ) -> Mutation[models.GetScheduleEntryInput, models.ScheduleEntryActionResult]:
        """Return the bound trashScheduleEntry Mutation, raising ValueError when omitted."""
        if self._trash_schedule_entry is None:
            raise ValueError("Basecamp trashScheduleEntry is not bound to this connection")
        return self._trash_schedule_entry

    def reposition_todo(self) -> Mutation[models.RepositionTodoInput, models.TodoActionResult]:
        """Return the bound repositionTodo Mutation, raising ValueError when omitted."""
        if self._reposition_todo is None:
            raise ValueError("Basecamp repositionTodo is not bound to this connection")
        return self._reposition_todo

    def reposition_todo_list(self) -> Mutation[models.RepositionTodoListInput, models.TodoListActionResult]:
        """Return the bound repositionTodoList Mutation, raising ValueError when omitted."""
        if self._reposition_todo_list is None:
            raise ValueError("Basecamp repositionTodoList is not bound to this connection")
        return self._reposition_todo_list

    def update_project(self) -> Mutation[models.UpdateProjectInput, models.Project]:
        """Return the bound updateProject Mutation, raising ValueError when omitted."""
        if self._update_project is None:
            raise ValueError("Basecamp updateProject is not bound to this connection")
        return self._update_project

    def update_todo_list(self) -> Mutation[models.UpdateTodoListInput, models.TodoList]:
        """Return the bound updateTodoList Mutation, raising ValueError when omitted."""
        if self._update_todo_list is None:
            raise ValueError("Basecamp updateTodoList is not bound to this connection")
        return self._update_todo_list

    def update_message(self) -> Mutation[models.UpdateMessageInput, models.Message]:
        """Return the bound updateMessage Mutation, raising ValueError when omitted."""
        if self._update_message is None:
            raise ValueError("Basecamp updateMessage is not bound to this connection")
        return self._update_message

    def publish_message(self) -> Mutation[models.GetMessageInput, models.Message]:
        """Return the bound publishMessage Mutation, raising ValueError when omitted."""
        if self._publish_message is None:
            raise ValueError("Basecamp publishMessage is not bound to this connection")
        return self._publish_message

    def grant_project_access(
        self,
    ) -> Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]:
        """Return the bound grantProjectAccess Mutation, raising ValueError when omitted."""
        if self._grant_project_access is None:
            raise ValueError("Basecamp grantProjectAccess is not bound to this connection")
        return self._grant_project_access

    def revoke_project_access(
        self,
    ) -> Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]:
        """Return the bound revokeProjectAccess Mutation, raising ValueError when omitted."""
        if self._revoke_project_access is None:
            raise ValueError("Basecamp revokeProjectAccess is not bound to this connection")
        return self._revoke_project_access

    def update_todo(self) -> Mutation[models.UpdateTodoInput, models.Todo]:
        """Return the bound updateTodo Mutation, raising ValueError when omitted."""
        if self._update_todo is None:
            raise ValueError("Basecamp updateTodo is not bound to this connection")
        return self._update_todo

    def update_schedule_entry(self) -> Mutation[models.UpdateScheduleEntryInput, models.ScheduleEntry]:
        """Return the bound updateScheduleEntry Mutation, raising ValueError when omitted."""
        if self._update_schedule_entry is None:
            raise ValueError("Basecamp updateScheduleEntry is not bound to this connection")
        return self._update_schedule_entry

    def create_project(self) -> Mutation[models.CreateProjectInput, models.Project]:
        """Return the bound createProject Mutation, raising ValueError when omitted."""
        if self._create_project is None:
            raise ValueError("Basecamp createProject is not bound to this connection")
        return self._create_project

    def create_todo_list(self) -> Mutation[models.CreateTodoListInput, models.TodoList]:
        """Return the bound createTodoList Mutation, raising ValueError when omitted."""
        if self._create_todo_list is None:
            raise ValueError("Basecamp createTodoList is not bound to this connection")
        return self._create_todo_list

    def create_todo(self) -> Mutation[models.CreateTodoInput, models.Todo]:
        """Return the bound createTodo Mutation, raising ValueError when omitted."""
        if self._create_todo is None:
            raise ValueError("Basecamp createTodo is not bound to this connection")
        return self._create_todo

    def create_message(self) -> Mutation[models.CreateMessageInput, models.Message]:
        """Return the bound createMessage Mutation, raising ValueError when omitted."""
        if self._create_message is None:
            raise ValueError("Basecamp createMessage is not bound to this connection")
        return self._create_message

    def create_schedule_entry(self) -> Mutation[models.CreateScheduleEntryInput, models.ScheduleEntry]:
        """Return the bound createScheduleEntry Mutation, raising ValueError when omitted."""
        if self._create_schedule_entry is None:
            raise ValueError("Basecamp createScheduleEntry is not bound to this connection")
        return self._create_schedule_entry

    def enroll_person(self) -> Mutation[models.EnrollPersonInput, models.EnrollmentResult]:
        """Return the bound enrollPerson Mutation, raising ValueError when omitted."""
        if self._enroll_person is None:
            raise ValueError("Basecamp enrollPerson is not bound to this connection")
        return self._enroll_person

    async def aclose(self) -> None:
        """Close the owned provider client after the Worker stops."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "basecamp.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Basecamp connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind every resource Query and account discovery to the same provider client."""
    if client is None:
        raise ValueError("Basecamp client is required")
    return Connection(
        reference,
        client.list_accounts(),
        client,
        list_projects=client.list_projects(),
        get_project=client.get_project(),
        list_todos=client.list_todos(),
        get_todo=client.get_todo(),
        list_people=client.list_people(),
        list_project_people=client.list_project_people(),
        get_person=client.get_person(),
        list_todo_lists=client.list_todo_lists(),
        get_todo_list=client.get_todo_list(),
        list_messages=client.list_messages(),
        get_message=client.get_message(),
        list_schedule_entries=client.list_schedule_entries(),
        get_schedule_entry=client.get_schedule_entry(),
        create_project=client.create_project(),
        create_todo_list=client.create_todo_list(),
        create_todo=client.create_todo(),
        create_message=client.create_message(),
        create_schedule_entry=client.create_schedule_entry(),
        enroll_person=client.enroll_person(),
        update_todo=client.update_todo(),
        update_schedule_entry=client.update_schedule_entry(),
        update_project=client.update_project(),
        update_todo_list=client.update_todo_list(),
        update_message=client.update_message(),
        publish_message=client.publish_message(),
        grant_project_access=client.grant_project_access(),
        revoke_project_access=client.revoke_project_access(),
        archive_project=client.archive_project(),
        unarchive_project=client.unarchive_project(),
        trash_project=client.trash_project(),
        pin_message=client.pin_message(),
        unpin_message=client.unpin_message(),
        trash_message=client.trash_message(),
        complete_todo=client.complete_todo(),
        uncomplete_todo=client.uncomplete_todo(),
        trash_todo=client.trash_todo(),
        trash_todo_list=client.trash_todo_list(),
        trash_schedule_entry=client.trash_schedule_entry(),
        reposition_todo=client.reposition_todo(),
        reposition_todo_list=client.reposition_todo_list(),
    )


def new_connection_with_operations(
    list_accounts: Query[models.ListAccountsInput, models.AccountsPage],
    reference: ConnectionRef,
    *,
    list_projects: Query[models.ListProjectsInput, models.ProjectsPage] | None = None,
    get_project: Query[models.GetProjectInput, models.Project] | None = None,
    list_todos: Query[models.ListTodosInput, models.TodosPage] | None = None,
    get_todo: Query[models.GetTodoInput, models.Todo] | None = None,
    list_people: Query[models.ListPeopleInput, models.PeoplePage] | None = None,
    list_project_people: Query[models.ListProjectPeopleInput, models.PeoplePage] | None = None,
    get_person: Query[models.GetPersonInput, models.Person] | None = None,
    list_todo_lists: Query[models.ListTodoListsInput, models.TodoListsPage] | None = None,
    get_todo_list: Query[models.GetTodoListInput, models.TodoList] | None = None,
    list_messages: Query[models.ListMessagesInput, models.MessagesPage] | None = None,
    get_message: Query[models.GetMessageInput, models.Message] | None = None,
    list_schedule_entries: Query[models.ListScheduleEntriesInput, models.ScheduleEntriesPage] | None = None,
    get_schedule_entry: Query[models.GetScheduleEntryInput, models.ScheduleEntry] | None = None,
    create_project: Mutation[models.CreateProjectInput, models.Project] | None = None,
    create_todo_list: Mutation[models.CreateTodoListInput, models.TodoList] | None = None,
    create_todo: Mutation[models.CreateTodoInput, models.Todo] | None = None,
    create_message: Mutation[models.CreateMessageInput, models.Message] | None = None,
    create_schedule_entry: Mutation[models.CreateScheduleEntryInput, models.ScheduleEntry] | None = None,
    enroll_person: Mutation[models.EnrollPersonInput, models.EnrollmentResult] | None = None,
    update_todo: Mutation[models.UpdateTodoInput, models.Todo] | None = None,
    update_schedule_entry: Mutation[models.UpdateScheduleEntryInput, models.ScheduleEntry] | None = None,
    update_project: Mutation[models.UpdateProjectInput, models.Project] | None = None,
    update_todo_list: Mutation[models.UpdateTodoListInput, models.TodoList] | None = None,
    update_message: Mutation[models.UpdateMessageInput, models.Message] | None = None,
    publish_message: Mutation[models.GetMessageInput, models.Message] | None = None,
    grant_project_access: Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]
    | None = None,
    revoke_project_access: Mutation[models.ProjectPersonAccessInput, models.ProjectPersonAccessResult]
    | None = None,
    archive_project: Mutation[models.GetProjectInput, models.ProjectActionResult] | None = None,
    unarchive_project: Mutation[models.GetProjectInput, models.ProjectActionResult] | None = None,
    trash_project: Mutation[models.GetProjectInput, models.ProjectActionResult] | None = None,
    pin_message: Mutation[models.GetMessageInput, models.MessageActionResult] | None = None,
    unpin_message: Mutation[models.GetMessageInput, models.MessageActionResult] | None = None,
    trash_message: Mutation[models.GetMessageInput, models.MessageActionResult] | None = None,
    complete_todo: Mutation[models.GetTodoInput, models.TodoActionResult] | None = None,
    uncomplete_todo: Mutation[models.GetTodoInput, models.TodoActionResult] | None = None,
    trash_todo: Mutation[models.GetTodoInput, models.TodoActionResult] | None = None,
    trash_todo_list: Mutation[models.GetTodoListInput, models.TodoListActionResult] | None = None,
    trash_schedule_entry: Mutation[models.GetScheduleEntryInput, models.ScheduleEntryActionResult]
    | None = None,
    reposition_todo: Mutation[models.RepositionTodoInput, models.TodoActionResult] | None = None,
    reposition_todo_list: Mutation[models.RepositionTodoListInput, models.TodoListActionResult] | None = None,
) -> Connection:
    """Bind supplied operations, preserving the account-only positional signature."""
    return Connection(
        reference,
        list_accounts,
        list_projects=list_projects,
        get_project=get_project,
        list_todos=list_todos,
        get_todo=get_todo,
        list_people=list_people,
        list_project_people=list_project_people,
        get_person=get_person,
        list_todo_lists=list_todo_lists,
        get_todo_list=get_todo_list,
        list_messages=list_messages,
        get_message=get_message,
        list_schedule_entries=list_schedule_entries,
        get_schedule_entry=get_schedule_entry,
        create_project=create_project,
        create_todo_list=create_todo_list,
        create_todo=create_todo,
        create_message=create_message,
        create_schedule_entry=create_schedule_entry,
        enroll_person=enroll_person,
        update_todo=update_todo,
        update_schedule_entry=update_schedule_entry,
        update_project=update_project,
        update_todo_list=update_todo_list,
        update_message=update_message,
        publish_message=publish_message,
        grant_project_access=grant_project_access,
        revoke_project_access=revoke_project_access,
        archive_project=archive_project,
        unarchive_project=unarchive_project,
        trash_project=trash_project,
        pin_message=pin_message,
        unpin_message=unpin_message,
        trash_message=trash_message,
        complete_todo=complete_todo,
        uncomplete_todo=uncomplete_todo,
        trash_todo=trash_todo,
        trash_todo_list=trash_todo_list,
        trash_schedule_entry=trash_schedule_entry,
        reposition_todo=reposition_todo,
        reposition_todo_list=reposition_todo_list,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Resolve the renewable project connection and bind its resource operations."""
    bound = generated.new_project_connection(project, connection_name, http_client)
    if bound._client is None:
        raise ValueError("Basecamp project connection requires its provider client")
    return new_connection(bound._client, bound.reference)
