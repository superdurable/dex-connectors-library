# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Account, AccountsPage, GetMessageInput, GetPersonInput, GetProjectInput, GetScheduleEntryInput, GetTodoInput, GetTodoListInput, ListAccountsInput, ListMessagesInput, ListPeopleInput, ListProjectPeopleInput, ListProjectsInput, ListScheduleEntriesInput, ListTodoListsInput, ListTodosInput, Message, MessagesPage, PeoplePage, Person, Project, ProjectsPage, ScheduleEntriesPage, ScheduleEntry, Todo, TodoList, TodoListsPage, TodosPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_MESSAGE_DEFINITION, GET_PERSON_DEFINITION, GET_PROJECT_DEFINITION, GET_SCHEDULE_ENTRY_DEFINITION, GET_TODO_DEFINITION, GET_TODO_LIST_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_MESSAGES_DEFINITION, LIST_PEOPLE_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_PEOPLE_DEFINITION, LIST_SCHEDULE_ENTRIES_DEFINITION, LIST_TODOS_DEFINITION, LIST_TODO_LISTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_accounts_listed(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_accounts_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_accounts_provider_rejected(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_accounts_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_accounts_invalid_response(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_accounts_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_accounts_defect(value: AccountsPage, failure: Failure | None = None) -> Case[AccountsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_accounts_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_accounts_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_accounts_listed_default() -> Case[AccountsPage]:
    return Case.branch_result(LISTED, AccountsPage(accounts=(Account(id='99999999', company='Example Company'),), offset=0, limit=100, total=1))

setattr(list_accounts_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def list_projects_listed(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_projects_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_projects_provider_rejected(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_projects_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_projects_invalid_response(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_projects_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_projects_defect(value: ProjectsPage, failure: Failure | None = None) -> Case[ProjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_projects_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_projects_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_projects_listed_default() -> Case[ProjectsPage]:
    return Case.branch_result(LISTED, ProjectsPage(projects=(Project(id='123', name='Example Project'),)))

setattr(list_projects_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def get_project_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def get_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def get_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def get_project_found_default() -> Case[Project]:
    return Case.branch_result(FOUND, Project(id='123', name='Example Project'))

setattr(get_project_found_default, '__module__', "dex_connectors.basecamp.basecampmock")

def list_schedule_entries_listed(value: ScheduleEntriesPage, failure: Failure | None = None) -> Case[ScheduleEntriesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_schedule_entries_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_schedule_entries_provider_rejected(value: ScheduleEntriesPage, failure: Failure | None = None) -> Case[ScheduleEntriesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_schedule_entries_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_schedule_entries_invalid_response(value: ScheduleEntriesPage, failure: Failure | None = None) -> Case[ScheduleEntriesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_schedule_entries_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_schedule_entries_defect(value: ScheduleEntriesPage, failure: Failure | None = None) -> Case[ScheduleEntriesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_schedule_entries_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_schedule_entries_retry(failure: Failure, after_seconds: float = 0) -> Case[ScheduleEntriesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_schedule_entries_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_schedule_entries_listed_default() -> Case[ScheduleEntriesPage]:
    return Case.branch_result(LISTED, ScheduleEntriesPage(entries=(ScheduleEntry(id='789', summary='Example Meeting', starts_at='2026-11-20T10:00:00Z', ends_at='2026-11-20T11:00:00Z'),)))

setattr(list_schedule_entries_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def get_schedule_entry_found(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_schedule_entry_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_schedule_entry_not_found(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_schedule_entry_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_schedule_entry_provider_rejected(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_schedule_entry_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def get_schedule_entry_invalid_response(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_schedule_entry_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def get_schedule_entry_defect(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_schedule_entry_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def get_schedule_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[ScheduleEntry]:
    return Case.retry(failure, after_seconds)

setattr(get_schedule_entry_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def get_schedule_entry_found_default() -> Case[ScheduleEntry]:
    return Case.branch_result(FOUND, ScheduleEntry(id='789', summary='Example Meeting', starts_at='2026-11-20T10:00:00Z', ends_at='2026-11-20T11:00:00Z'))

setattr(get_schedule_entry_found_default, '__module__', "dex_connectors.basecamp.basecampmock")

def list_messages_listed(value: MessagesPage, failure: Failure | None = None) -> Case[MessagesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_messages_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_messages_provider_rejected(value: MessagesPage, failure: Failure | None = None) -> Case[MessagesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_messages_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_messages_invalid_response(value: MessagesPage, failure: Failure | None = None) -> Case[MessagesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_messages_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_messages_defect(value: MessagesPage, failure: Failure | None = None) -> Case[MessagesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_messages_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_messages_retry(failure: Failure, after_seconds: float = 0) -> Case[MessagesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_messages_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_messages_listed_default() -> Case[MessagesPage]:
    return Case.branch_result(LISTED, MessagesPage(messages=(Message(id='789', subject='Example Message', status='active'),)))

setattr(list_messages_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def get_message_found(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_message_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_message_not_found(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_message_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_message_provider_rejected(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_message_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def get_message_invalid_response(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_message_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def get_message_defect(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_message_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def get_message_retry(failure: Failure, after_seconds: float = 0) -> Case[Message]:
    return Case.retry(failure, after_seconds)

setattr(get_message_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def get_message_found_default() -> Case[Message]:
    return Case.branch_result(FOUND, Message(id='789', subject='Example Message', status='active'))

setattr(get_message_found_default, '__module__', "dex_connectors.basecamp.basecampmock")

def list_people_listed(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_people_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_people_provider_rejected(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_people_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_people_invalid_response(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_people_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_people_defect(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_people_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_people_retry(failure: Failure, after_seconds: float = 0) -> Case[PeoplePage]:
    return Case.retry(failure, after_seconds)

setattr(list_people_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_people_listed_default() -> Case[PeoplePage]:
    return Case.branch_result(LISTED, PeoplePage(people=(Person(id='789', name='Example Person'),)))

setattr(list_people_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def list_project_people_listed(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_project_people_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_project_people_provider_rejected(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_project_people_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_project_people_invalid_response(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_project_people_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_project_people_defect(value: PeoplePage, failure: Failure | None = None) -> Case[PeoplePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_project_people_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_project_people_retry(failure: Failure, after_seconds: float = 0) -> Case[PeoplePage]:
    return Case.retry(failure, after_seconds)

setattr(list_project_people_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_project_people_listed_default() -> Case[PeoplePage]:
    return Case.branch_result(LISTED, PeoplePage(people=(Person(id='789', name='Example Person'),)))

setattr(list_project_people_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def get_person_found(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_person_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_person_not_found(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_person_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_person_provider_rejected(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_person_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def get_person_invalid_response(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_person_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def get_person_defect(value: Person, failure: Failure | None = None) -> Case[Person]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_person_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def get_person_retry(failure: Failure, after_seconds: float = 0) -> Case[Person]:
    return Case.retry(failure, after_seconds)

setattr(get_person_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def get_person_found_default() -> Case[Person]:
    return Case.branch_result(FOUND, Person(id='789', name='Example Person'))

setattr(get_person_found_default, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todo_lists_listed(value: TodoListsPage, failure: Failure | None = None) -> Case[TodoListsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_todo_lists_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todo_lists_provider_rejected(value: TodoListsPage, failure: Failure | None = None) -> Case[TodoListsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_todo_lists_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todo_lists_invalid_response(value: TodoListsPage, failure: Failure | None = None) -> Case[TodoListsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_todo_lists_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todo_lists_defect(value: TodoListsPage, failure: Failure | None = None) -> Case[TodoListsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_todo_lists_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todo_lists_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoListsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_todo_lists_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todo_lists_listed_default() -> Case[TodoListsPage]:
    return Case.branch_result(LISTED, TodoListsPage(todo_lists=(TodoList(id='456', name='Example List'),)))

setattr(list_todo_lists_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_list_found(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_todo_list_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_list_not_found(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_todo_list_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_list_provider_rejected(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_todo_list_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_list_invalid_response(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_todo_list_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_list_defect(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_todo_list_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_list_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoList]:
    return Case.retry(failure, after_seconds)

setattr(get_todo_list_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_list_found_default() -> Case[TodoList]:
    return Case.branch_result(FOUND, TodoList(id='456', name='Example List'))

setattr(get_todo_list_found_default, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todos_listed(value: TodosPage, failure: Failure | None = None) -> Case[TodosPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_todos_listed, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todos_provider_rejected(value: TodosPage, failure: Failure | None = None) -> Case[TodosPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_todos_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todos_invalid_response(value: TodosPage, failure: Failure | None = None) -> Case[TodosPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_todos_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todos_defect(value: TodosPage, failure: Failure | None = None) -> Case[TodosPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_todos_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todos_retry(failure: Failure, after_seconds: float = 0) -> Case[TodosPage]:
    return Case.retry(failure, after_seconds)

setattr(list_todos_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def list_todos_listed_default() -> Case[TodosPage]:
    return Case.branch_result(LISTED, TodosPage(todos=(Todo(id='456', content='Example task', completed=False),)))

setattr(list_todos_listed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_found(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_todo_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_not_found(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_todo_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_provider_rejected(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_todo_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_invalid_response(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_todo_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_defect(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_todo_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_retry(failure: Failure, after_seconds: float = 0) -> Case[Todo]:
    return Case.retry(failure, after_seconds)

setattr(get_todo_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def get_todo_found_default() -> Case[Todo]:
    return Case.branch_result(FOUND, Todo(id='456', content='Example task', completed=False))

setattr(get_todo_found_default, '__module__', "dex_connectors.basecamp.basecampmock")


class Mock:

    def __init__(self, connection_name: str = "basecamp") -> None:
        self.list_accounts_script: Query[ListAccountsInput, AccountsPage] = Query(LIST_ACCOUNTS_DEFINITION)
        self.list_accounts_script.default(list_accounts_listed_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectsPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_listed_default())
        self.get_project_script: Query[GetProjectInput, Project] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.list_schedule_entries_script: Query[ListScheduleEntriesInput, ScheduleEntriesPage] = Query(LIST_SCHEDULE_ENTRIES_DEFINITION)
        self.list_schedule_entries_script.default(list_schedule_entries_listed_default())
        self.get_schedule_entry_script: Query[GetScheduleEntryInput, ScheduleEntry] = Query(GET_SCHEDULE_ENTRY_DEFINITION)
        self.get_schedule_entry_script.default(get_schedule_entry_found_default())
        self.list_messages_script: Query[ListMessagesInput, MessagesPage] = Query(LIST_MESSAGES_DEFINITION)
        self.list_messages_script.default(list_messages_listed_default())
        self.get_message_script: Query[GetMessageInput, Message] = Query(GET_MESSAGE_DEFINITION)
        self.get_message_script.default(get_message_found_default())
        self.list_people_script: Query[ListPeopleInput, PeoplePage] = Query(LIST_PEOPLE_DEFINITION)
        self.list_people_script.default(list_people_listed_default())
        self.list_project_people_script: Query[ListProjectPeopleInput, PeoplePage] = Query(LIST_PROJECT_PEOPLE_DEFINITION)
        self.list_project_people_script.default(list_project_people_listed_default())
        self.get_person_script: Query[GetPersonInput, Person] = Query(GET_PERSON_DEFINITION)
        self.get_person_script.default(get_person_found_default())
        self.list_todo_lists_script: Query[ListTodoListsInput, TodoListsPage] = Query(LIST_TODO_LISTS_DEFINITION)
        self.list_todo_lists_script.default(list_todo_lists_listed_default())
        self.get_todo_list_script: Query[GetTodoListInput, TodoList] = Query(GET_TODO_LIST_DEFINITION)
        self.get_todo_list_script.default(get_todo_list_found_default())
        self.list_todos_script: Query[ListTodosInput, TodosPage] = Query(LIST_TODOS_DEFINITION)
        self.list_todos_script.default(list_todos_listed_default())
        self.get_todo_script: Query[GetTodoInput, Todo] = Query(GET_TODO_DEFINITION)
        self.get_todo_script.default(get_todo_found_default())
        self._connection = new_connection_with_operations(
            list_accounts=self.list_accounts_script,
            list_projects=self.list_projects_script,
            get_project=self.get_project_script,
            list_schedule_entries=self.list_schedule_entries_script,
            get_schedule_entry=self.get_schedule_entry_script,
            list_messages=self.list_messages_script,
            get_message=self.get_message_script,
            list_people=self.list_people_script,
            list_project_people=self.list_project_people_script,
            get_person=self.get_person_script,
            list_todo_lists=self.list_todo_lists_script,
            get_todo_list=self.get_todo_list_script,
            list_todos=self.list_todos_script,
            get_todo=self.get_todo_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.basecamp.basecampmock")

__all__ = [
    "Mock",
    "list_accounts_listed",
    "list_accounts_provider_rejected",
    "list_accounts_invalid_response",
    "list_accounts_defect",
    "list_accounts_retry",
    "list_accounts_listed_default",
    "list_projects_listed",
    "list_projects_provider_rejected",
    "list_projects_invalid_response",
    "list_projects_defect",
    "list_projects_retry",
    "list_projects_listed_default",
    "get_project_found",
    "get_project_not_found",
    "get_project_provider_rejected",
    "get_project_invalid_response",
    "get_project_defect",
    "get_project_retry",
    "get_project_found_default",
    "list_schedule_entries_listed",
    "list_schedule_entries_provider_rejected",
    "list_schedule_entries_invalid_response",
    "list_schedule_entries_defect",
    "list_schedule_entries_retry",
    "list_schedule_entries_listed_default",
    "get_schedule_entry_found",
    "get_schedule_entry_not_found",
    "get_schedule_entry_provider_rejected",
    "get_schedule_entry_invalid_response",
    "get_schedule_entry_defect",
    "get_schedule_entry_retry",
    "get_schedule_entry_found_default",
    "list_messages_listed",
    "list_messages_provider_rejected",
    "list_messages_invalid_response",
    "list_messages_defect",
    "list_messages_retry",
    "list_messages_listed_default",
    "get_message_found",
    "get_message_not_found",
    "get_message_provider_rejected",
    "get_message_invalid_response",
    "get_message_defect",
    "get_message_retry",
    "get_message_found_default",
    "list_people_listed",
    "list_people_provider_rejected",
    "list_people_invalid_response",
    "list_people_defect",
    "list_people_retry",
    "list_people_listed_default",
    "list_project_people_listed",
    "list_project_people_provider_rejected",
    "list_project_people_invalid_response",
    "list_project_people_defect",
    "list_project_people_retry",
    "list_project_people_listed_default",
    "get_person_found",
    "get_person_not_found",
    "get_person_provider_rejected",
    "get_person_invalid_response",
    "get_person_defect",
    "get_person_retry",
    "get_person_found_default",
    "list_todo_lists_listed",
    "list_todo_lists_provider_rejected",
    "list_todo_lists_invalid_response",
    "list_todo_lists_defect",
    "list_todo_lists_retry",
    "list_todo_lists_listed_default",
    "get_todo_list_found",
    "get_todo_list_not_found",
    "get_todo_list_provider_rejected",
    "get_todo_list_invalid_response",
    "get_todo_list_defect",
    "get_todo_list_retry",
    "get_todo_list_found_default",
    "list_todos_listed",
    "list_todos_provider_rejected",
    "list_todos_invalid_response",
    "list_todos_defect",
    "list_todos_retry",
    "list_todos_listed_default",
    "get_todo_found",
    "get_todo_not_found",
    "get_todo_provider_rejected",
    "get_todo_invalid_response",
    "get_todo_defect",
    "get_todo_retry",
    "get_todo_found_default",
]
