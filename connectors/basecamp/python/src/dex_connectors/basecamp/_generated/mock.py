# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Account, AccountsPage, CreateMessageInput, CreateProjectInput, CreateScheduleEntryInput, CreateTodoInput, CreateTodoListInput, EnrollPersonInput, EnrollmentResult, GetMessageInput, GetPersonInput, GetProjectInput, GetScheduleEntryInput, GetTodoInput, GetTodoListInput, ListAccountsInput, ListMessagesInput, ListPeopleInput, ListProjectPeopleInput, ListProjectsInput, ListScheduleEntriesInput, ListTodoListsInput, ListTodosInput, Message, MessageActionResult, MessagesPage, PeoplePage, Person, Project, ProjectActionResult, ProjectPersonAccessInput, ProjectPersonAccessResult, ProjectsPage, RepositionTodoInput, RepositionTodoListInput, ScheduleEntriesPage, ScheduleEntry, ScheduleEntryActionResult, Todo, TodoActionResult, TodoList, TodoListActionResult, TodoListsPage, TodosPage, UpdateMessageInput, UpdateProjectInput, UpdateScheduleEntryInput, UpdateTodoInput, UpdateTodoListInput
from .definitions import CONNECTOR_ID, ACTIVE, ARCHIVED, ARCHIVE_PROJECT_DEFINITION, COMPLETED, COMPLETE_TODO_DEFINITION, CREATED, CREATE_MESSAGE_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_SCHEDULE_ENTRY_DEFINITION, CREATE_TODO_DEFINITION, CREATE_TODO_LIST_DEFINITION, DEFECT, ENROLLED, ENROLL_PERSON_DEFINITION, FOUND, GET_MESSAGE_DEFINITION, GET_PERSON_DEFINITION, GET_PROJECT_DEFINITION, GET_SCHEDULE_ENTRY_DEFINITION, GET_TODO_DEFINITION, GET_TODO_LIST_DEFINITION, GRANTED, GRANT_PROJECT_ACCESS_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ACCOUNTS_DEFINITION, LIST_MESSAGES_DEFINITION, LIST_PEOPLE_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_PEOPLE_DEFINITION, LIST_SCHEDULE_ENTRIES_DEFINITION, LIST_TODOS_DEFINITION, LIST_TODO_LISTS_DEFINITION, NOT_FOUND, PINNED, PIN_MESSAGE_DEFINITION, PROVIDER_REJECTED, PUBLISHED, PUBLISH_MESSAGE_DEFINITION, REPOSITIONED, REPOSITION_TODO_DEFINITION, REPOSITION_TODO_LIST_DEFINITION, REVOKED, REVOKE_PROJECT_ACCESS_DEFINITION, TRASHED, TRASH_MESSAGE_DEFINITION, TRASH_PROJECT_DEFINITION, TRASH_SCHEDULE_ENTRY_DEFINITION, TRASH_TODO_DEFINITION, TRASH_TODO_LIST_DEFINITION, UNARCHIVE_PROJECT_DEFINITION, UNCERTAIN, UNCOMPLETE_TODO_DEFINITION, UNPINNED, UNPIN_MESSAGE_DEFINITION, UPDATED, UPDATE_MESSAGE_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_SCHEDULE_ENTRY_DEFINITION, UPDATE_TODO_DEFINITION, UPDATE_TODO_LIST_DEFINITION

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

def archive_project_archived(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(ARCHIVED, value, failure)

setattr(archive_project_archived, '__module__', "dex_connectors.basecamp.basecampmock")

def archive_project_not_found(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(archive_project_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def archive_project_provider_rejected(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(archive_project_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def archive_project_defect(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(archive_project_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def archive_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectActionResult]:
    return Case.retry(failure, after_seconds)

setattr(archive_project_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def archive_project_archived_default() -> Case[ProjectActionResult]:
    return Case.branch_result(ARCHIVED, ProjectActionResult(project_id='123', status='archived'))

setattr(archive_project_archived_default, '__module__', "dex_connectors.basecamp.basecampmock")

def unarchive_project_active(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(ACTIVE, value, failure)

setattr(unarchive_project_active, '__module__', "dex_connectors.basecamp.basecampmock")

def unarchive_project_not_found(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(unarchive_project_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def unarchive_project_provider_rejected(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unarchive_project_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def unarchive_project_defect(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unarchive_project_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def unarchive_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectActionResult]:
    return Case.retry(failure, after_seconds)

setattr(unarchive_project_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def unarchive_project_active_default() -> Case[ProjectActionResult]:
    return Case.branch_result(ACTIVE, ProjectActionResult(project_id='123', status='active'))

setattr(unarchive_project_active_default, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_project_trashed(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(TRASHED, value, failure)

setattr(trash_project_trashed, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_project_not_found(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(trash_project_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_project_provider_rejected(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trash_project_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_project_defect(value: ProjectActionResult, failure: Failure | None = None) -> Case[ProjectActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trash_project_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectActionResult]:
    return Case.retry(failure, after_seconds)

setattr(trash_project_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_project_trashed_default() -> Case[ProjectActionResult]:
    return Case.branch_result(TRASHED, ProjectActionResult(project_id='123', status='trashed'))

setattr(trash_project_trashed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def pin_message_pinned(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PINNED, value, failure)

setattr(pin_message_pinned, '__module__', "dex_connectors.basecamp.basecampmock")

def pin_message_not_found(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(pin_message_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def pin_message_provider_rejected(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(pin_message_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def pin_message_defect(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(pin_message_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def pin_message_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageActionResult]:
    return Case.retry(failure, after_seconds)

setattr(pin_message_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def pin_message_pinned_default() -> Case[MessageActionResult]:
    return Case.branch_result(PINNED, MessageActionResult(message_id='789', status='pinned'))

setattr(pin_message_pinned_default, '__module__', "dex_connectors.basecamp.basecampmock")

def unpin_message_unpinned(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(UNPINNED, value, failure)

setattr(unpin_message_unpinned, '__module__', "dex_connectors.basecamp.basecampmock")

def unpin_message_not_found(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(unpin_message_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def unpin_message_provider_rejected(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(unpin_message_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def unpin_message_defect(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(unpin_message_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def unpin_message_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageActionResult]:
    return Case.retry(failure, after_seconds)

setattr(unpin_message_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def unpin_message_unpinned_default() -> Case[MessageActionResult]:
    return Case.branch_result(UNPINNED, MessageActionResult(message_id='789', status='unpinned'))

setattr(unpin_message_unpinned_default, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_message_trashed(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(TRASHED, value, failure)

setattr(trash_message_trashed, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_message_not_found(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(trash_message_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_message_provider_rejected(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trash_message_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_message_defect(value: MessageActionResult, failure: Failure | None = None) -> Case[MessageActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trash_message_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_message_retry(failure: Failure, after_seconds: float = 0) -> Case[MessageActionResult]:
    return Case.retry(failure, after_seconds)

setattr(trash_message_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_message_trashed_default() -> Case[MessageActionResult]:
    return Case.branch_result(TRASHED, MessageActionResult(message_id='789', status='trashed'))

setattr(trash_message_trashed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def complete_todo_completed(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(COMPLETED, value, failure)

setattr(complete_todo_completed, '__module__', "dex_connectors.basecamp.basecampmock")

def complete_todo_not_found(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(complete_todo_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def complete_todo_provider_rejected(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(complete_todo_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def complete_todo_defect(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(complete_todo_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def complete_todo_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoActionResult]:
    return Case.retry(failure, after_seconds)

setattr(complete_todo_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def complete_todo_completed_default() -> Case[TodoActionResult]:
    return Case.branch_result(COMPLETED, TodoActionResult(todo_id='321', status='completed'))

setattr(complete_todo_completed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def uncomplete_todo_active(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(ACTIVE, value, failure)

setattr(uncomplete_todo_active, '__module__', "dex_connectors.basecamp.basecampmock")

def uncomplete_todo_not_found(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(uncomplete_todo_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def uncomplete_todo_provider_rejected(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(uncomplete_todo_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def uncomplete_todo_defect(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(uncomplete_todo_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def uncomplete_todo_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoActionResult]:
    return Case.retry(failure, after_seconds)

setattr(uncomplete_todo_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def uncomplete_todo_active_default() -> Case[TodoActionResult]:
    return Case.branch_result(ACTIVE, TodoActionResult(todo_id='321', status='active'))

setattr(uncomplete_todo_active_default, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_trashed(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(TRASHED, value, failure)

setattr(trash_todo_trashed, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_not_found(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(trash_todo_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_provider_rejected(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trash_todo_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_defect(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trash_todo_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoActionResult]:
    return Case.retry(failure, after_seconds)

setattr(trash_todo_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_trashed_default() -> Case[TodoActionResult]:
    return Case.branch_result(TRASHED, TodoActionResult(todo_id='321', status='trashed'))

setattr(trash_todo_trashed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_list_trashed(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(TRASHED, value, failure)

setattr(trash_todo_list_trashed, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_list_not_found(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(trash_todo_list_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_list_provider_rejected(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trash_todo_list_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_list_defect(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trash_todo_list_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_list_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoListActionResult]:
    return Case.retry(failure, after_seconds)

setattr(trash_todo_list_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_todo_list_trashed_default() -> Case[TodoListActionResult]:
    return Case.branch_result(TRASHED, TodoListActionResult(todo_list_id='456', status='trashed'))

setattr(trash_todo_list_trashed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_schedule_entry_trashed(value: ScheduleEntryActionResult, failure: Failure | None = None) -> Case[ScheduleEntryActionResult]:
    return Case.branch_result(TRASHED, value, failure)

setattr(trash_schedule_entry_trashed, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_schedule_entry_not_found(value: ScheduleEntryActionResult, failure: Failure | None = None) -> Case[ScheduleEntryActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(trash_schedule_entry_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_schedule_entry_provider_rejected(value: ScheduleEntryActionResult, failure: Failure | None = None) -> Case[ScheduleEntryActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(trash_schedule_entry_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_schedule_entry_defect(value: ScheduleEntryActionResult, failure: Failure | None = None) -> Case[ScheduleEntryActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(trash_schedule_entry_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_schedule_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[ScheduleEntryActionResult]:
    return Case.retry(failure, after_seconds)

setattr(trash_schedule_entry_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def trash_schedule_entry_trashed_default() -> Case[ScheduleEntryActionResult]:
    return Case.branch_result(TRASHED, ScheduleEntryActionResult(entry_id='789', status='trashed'))

setattr(trash_schedule_entry_trashed_default, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_repositioned(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(REPOSITIONED, value, failure)

setattr(reposition_todo_repositioned, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_not_found(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(reposition_todo_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_provider_rejected(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(reposition_todo_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_defect(value: TodoActionResult, failure: Failure | None = None) -> Case[TodoActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(reposition_todo_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoActionResult]:
    return Case.retry(failure, after_seconds)

setattr(reposition_todo_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_repositioned_default() -> Case[TodoActionResult]:
    return Case.branch_result(REPOSITIONED, TodoActionResult(todo_id='321', status='repositioned'))

setattr(reposition_todo_repositioned_default, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_list_repositioned(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(REPOSITIONED, value, failure)

setattr(reposition_todo_list_repositioned, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_list_not_found(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(reposition_todo_list_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_list_provider_rejected(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(reposition_todo_list_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_list_defect(value: TodoListActionResult, failure: Failure | None = None) -> Case[TodoListActionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(reposition_todo_list_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_list_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoListActionResult]:
    return Case.retry(failure, after_seconds)

setattr(reposition_todo_list_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def reposition_todo_list_repositioned_default() -> Case[TodoListActionResult]:
    return Case.branch_result(REPOSITIONED, TodoListActionResult(todo_list_id='456', status='repositioned'))

setattr(reposition_todo_list_repositioned_default, '__module__', "dex_connectors.basecamp.basecampmock")

def update_project_updated(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_updated, '__module__', "dex_connectors.basecamp.basecampmock")

def update_project_not_found(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def update_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def update_project_invalid_response(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_project_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def update_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def update_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(update_project_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def update_project_updated_default() -> Case[Project]:
    return Case.branch_result(UPDATED, Project(id='123', name='Example Project'))

setattr(update_project_updated_default, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_list_updated(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_todo_list_updated, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_list_not_found(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_todo_list_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_list_provider_rejected(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_todo_list_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_list_invalid_response(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_todo_list_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_list_defect(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_todo_list_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_list_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoList]:
    return Case.retry(failure, after_seconds)

setattr(update_todo_list_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_list_updated_default() -> Case[TodoList]:
    return Case.branch_result(UPDATED, TodoList(id='456', name='Example List'))

setattr(update_todo_list_updated_default, '__module__', "dex_connectors.basecamp.basecampmock")

def update_message_updated(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_message_updated, '__module__', "dex_connectors.basecamp.basecampmock")

def update_message_not_found(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_message_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def update_message_provider_rejected(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_message_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def update_message_invalid_response(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_message_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def update_message_defect(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_message_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def update_message_retry(failure: Failure, after_seconds: float = 0) -> Case[Message]:
    return Case.retry(failure, after_seconds)

setattr(update_message_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def update_message_updated_default() -> Case[Message]:
    return Case.branch_result(UPDATED, Message(id='789', subject='Example Message', status='active'))

setattr(update_message_updated_default, '__module__', "dex_connectors.basecamp.basecampmock")

def publish_message_published(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(PUBLISHED, value, failure)

setattr(publish_message_published, '__module__', "dex_connectors.basecamp.basecampmock")

def publish_message_not_found(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(publish_message_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def publish_message_provider_rejected(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_message_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def publish_message_invalid_response(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(publish_message_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def publish_message_defect(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_message_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def publish_message_retry(failure: Failure, after_seconds: float = 0) -> Case[Message]:
    return Case.retry(failure, after_seconds)

setattr(publish_message_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def publish_message_published_default() -> Case[Message]:
    return Case.branch_result(PUBLISHED, Message(id='789', subject='Example Message', status='active'))

setattr(publish_message_published_default, '__module__', "dex_connectors.basecamp.basecampmock")

def grant_project_access_granted(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(GRANTED, value, failure)

setattr(grant_project_access_granted, '__module__', "dex_connectors.basecamp.basecampmock")

def grant_project_access_not_found(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(grant_project_access_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def grant_project_access_provider_rejected(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(grant_project_access_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def grant_project_access_defect(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(grant_project_access_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def grant_project_access_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectPersonAccessResult]:
    return Case.retry(failure, after_seconds)

setattr(grant_project_access_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def grant_project_access_granted_default() -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(GRANTED, ProjectPersonAccessResult(project_id='456', person_id='789', access='granted'))

setattr(grant_project_access_granted_default, '__module__', "dex_connectors.basecamp.basecampmock")

def revoke_project_access_revoked(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(REVOKED, value, failure)

setattr(revoke_project_access_revoked, '__module__', "dex_connectors.basecamp.basecampmock")

def revoke_project_access_not_found(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(revoke_project_access_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def revoke_project_access_provider_rejected(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(revoke_project_access_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def revoke_project_access_defect(value: ProjectPersonAccessResult, failure: Failure | None = None) -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(revoke_project_access_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def revoke_project_access_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectPersonAccessResult]:
    return Case.retry(failure, after_seconds)

setattr(revoke_project_access_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def revoke_project_access_revoked_default() -> Case[ProjectPersonAccessResult]:
    return Case.branch_result(REVOKED, ProjectPersonAccessResult(project_id='456', person_id='789', access='revoked'))

setattr(revoke_project_access_revoked_default, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_updated(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_todo_updated, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_not_found(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_todo_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_provider_rejected(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_todo_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_invalid_response(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_todo_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_defect(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_todo_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_retry(failure: Failure, after_seconds: float = 0) -> Case[Todo]:
    return Case.retry(failure, after_seconds)

setattr(update_todo_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def update_todo_updated_default() -> Case[Todo]:
    return Case.branch_result(UPDATED, Todo(id='321', content='Example task', completed=False))

setattr(update_todo_updated_default, '__module__', "dex_connectors.basecamp.basecampmock")

def update_schedule_entry_updated(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_schedule_entry_updated, '__module__', "dex_connectors.basecamp.basecampmock")

def update_schedule_entry_not_found(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_schedule_entry_not_found, '__module__', "dex_connectors.basecamp.basecampmock")

def update_schedule_entry_provider_rejected(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_schedule_entry_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def update_schedule_entry_invalid_response(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_schedule_entry_invalid_response, '__module__', "dex_connectors.basecamp.basecampmock")

def update_schedule_entry_defect(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_schedule_entry_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def update_schedule_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[ScheduleEntry]:
    return Case.retry(failure, after_seconds)

setattr(update_schedule_entry_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def update_schedule_entry_updated_default() -> Case[ScheduleEntry]:
    return Case.branch_result(UPDATED, ScheduleEntry(id='789', summary='Example Meeting', starts_at='2026-11-20T10:00:00Z', ends_at='2026-11-20T11:00:00Z'))

setattr(update_schedule_entry_updated_default, '__module__', "dex_connectors.basecamp.basecampmock")

def create_project_created(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_project_created, '__module__', "dex_connectors.basecamp.basecampmock")

def create_project_provider_rejected(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_project_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def create_project_defect(value: Project, failure: Failure | None = None) -> Case[Project]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_project_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def create_project_uncertain(value: Project, failure: Failure) -> Case[Project]:
    return Case.uncertain(value, failure)

setattr(create_project_uncertain, '__module__', "dex_connectors.basecamp.basecampmock")

def create_project_retry(failure: Failure, after_seconds: float = 0) -> Case[Project]:
    return Case.retry(failure, after_seconds)

setattr(create_project_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def create_project_created_default() -> Case[Project]:
    return Case.branch_result(CREATED, Project(id='123', name='Example Project'))

setattr(create_project_created_default, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_list_created(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_todo_list_created, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_list_provider_rejected(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_todo_list_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_list_defect(value: TodoList, failure: Failure | None = None) -> Case[TodoList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_todo_list_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_list_uncertain(value: TodoList, failure: Failure) -> Case[TodoList]:
    return Case.uncertain(value, failure)

setattr(create_todo_list_uncertain, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_list_retry(failure: Failure, after_seconds: float = 0) -> Case[TodoList]:
    return Case.retry(failure, after_seconds)

setattr(create_todo_list_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_list_created_default() -> Case[TodoList]:
    return Case.branch_result(CREATED, TodoList(id='456', name='Example List'))

setattr(create_todo_list_created_default, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_created(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_todo_created, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_provider_rejected(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_todo_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_defect(value: Todo, failure: Failure | None = None) -> Case[Todo]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_todo_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_uncertain(value: Todo, failure: Failure) -> Case[Todo]:
    return Case.uncertain(value, failure)

setattr(create_todo_uncertain, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_retry(failure: Failure, after_seconds: float = 0) -> Case[Todo]:
    return Case.retry(failure, after_seconds)

setattr(create_todo_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def create_todo_created_default() -> Case[Todo]:
    return Case.branch_result(CREATED, Todo(id='321', content='Example task', completed=False))

setattr(create_todo_created_default, '__module__', "dex_connectors.basecamp.basecampmock")

def create_message_created(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_message_created, '__module__', "dex_connectors.basecamp.basecampmock")

def create_message_provider_rejected(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_message_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def create_message_defect(value: Message, failure: Failure | None = None) -> Case[Message]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_message_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def create_message_uncertain(value: Message, failure: Failure) -> Case[Message]:
    return Case.uncertain(value, failure)

setattr(create_message_uncertain, '__module__', "dex_connectors.basecamp.basecampmock")

def create_message_retry(failure: Failure, after_seconds: float = 0) -> Case[Message]:
    return Case.retry(failure, after_seconds)

setattr(create_message_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def create_message_created_default() -> Case[Message]:
    return Case.branch_result(CREATED, Message(id='789', subject='Example Message', status='drafted'))

setattr(create_message_created_default, '__module__', "dex_connectors.basecamp.basecampmock")

def create_schedule_entry_created(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_schedule_entry_created, '__module__', "dex_connectors.basecamp.basecampmock")

def create_schedule_entry_provider_rejected(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_schedule_entry_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def create_schedule_entry_defect(value: ScheduleEntry, failure: Failure | None = None) -> Case[ScheduleEntry]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_schedule_entry_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def create_schedule_entry_uncertain(value: ScheduleEntry, failure: Failure) -> Case[ScheduleEntry]:
    return Case.uncertain(value, failure)

setattr(create_schedule_entry_uncertain, '__module__', "dex_connectors.basecamp.basecampmock")

def create_schedule_entry_retry(failure: Failure, after_seconds: float = 0) -> Case[ScheduleEntry]:
    return Case.retry(failure, after_seconds)

setattr(create_schedule_entry_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def create_schedule_entry_created_default() -> Case[ScheduleEntry]:
    return Case.branch_result(CREATED, ScheduleEntry(id='789', summary='Example Meeting', starts_at='2026-11-20T10:00:00Z', ends_at='2026-11-20T11:00:00Z'))

setattr(create_schedule_entry_created_default, '__module__', "dex_connectors.basecamp.basecampmock")

def enroll_person_enrolled(value: EnrollmentResult, failure: Failure | None = None) -> Case[EnrollmentResult]:
    return Case.branch_result(ENROLLED, value, failure)

setattr(enroll_person_enrolled, '__module__', "dex_connectors.basecamp.basecampmock")

def enroll_person_provider_rejected(value: EnrollmentResult, failure: Failure | None = None) -> Case[EnrollmentResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(enroll_person_provider_rejected, '__module__', "dex_connectors.basecamp.basecampmock")

def enroll_person_defect(value: EnrollmentResult, failure: Failure | None = None) -> Case[EnrollmentResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(enroll_person_defect, '__module__', "dex_connectors.basecamp.basecampmock")

def enroll_person_uncertain(value: EnrollmentResult, failure: Failure) -> Case[EnrollmentResult]:
    return Case.uncertain(value, failure)

setattr(enroll_person_uncertain, '__module__', "dex_connectors.basecamp.basecampmock")

def enroll_person_retry(failure: Failure, after_seconds: float = 0) -> Case[EnrollmentResult]:
    return Case.retry(failure, after_seconds)

setattr(enroll_person_retry, '__module__', "dex_connectors.basecamp.basecampmock")

def enroll_person_enrolled_default() -> Case[EnrollmentResult]:
    return Case.branch_result(ENROLLED, EnrollmentResult(person=Person(id='789', name='Example Person'), status='created'))

setattr(enroll_person_enrolled_default, '__module__', "dex_connectors.basecamp.basecampmock")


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
        self.archive_project_script: Mutation[GetProjectInput, ProjectActionResult] = Mutation(ARCHIVE_PROJECT_DEFINITION)
        self.archive_project_script.default(archive_project_archived_default())
        self.unarchive_project_script: Mutation[GetProjectInput, ProjectActionResult] = Mutation(UNARCHIVE_PROJECT_DEFINITION)
        self.unarchive_project_script.default(unarchive_project_active_default())
        self.trash_project_script: Mutation[GetProjectInput, ProjectActionResult] = Mutation(TRASH_PROJECT_DEFINITION)
        self.trash_project_script.default(trash_project_trashed_default())
        self.pin_message_script: Mutation[GetMessageInput, MessageActionResult] = Mutation(PIN_MESSAGE_DEFINITION)
        self.pin_message_script.default(pin_message_pinned_default())
        self.unpin_message_script: Mutation[GetMessageInput, MessageActionResult] = Mutation(UNPIN_MESSAGE_DEFINITION)
        self.unpin_message_script.default(unpin_message_unpinned_default())
        self.trash_message_script: Mutation[GetMessageInput, MessageActionResult] = Mutation(TRASH_MESSAGE_DEFINITION)
        self.trash_message_script.default(trash_message_trashed_default())
        self.complete_todo_script: Mutation[GetTodoInput, TodoActionResult] = Mutation(COMPLETE_TODO_DEFINITION)
        self.complete_todo_script.default(complete_todo_completed_default())
        self.uncomplete_todo_script: Mutation[GetTodoInput, TodoActionResult] = Mutation(UNCOMPLETE_TODO_DEFINITION)
        self.uncomplete_todo_script.default(uncomplete_todo_active_default())
        self.trash_todo_script: Mutation[GetTodoInput, TodoActionResult] = Mutation(TRASH_TODO_DEFINITION)
        self.trash_todo_script.default(trash_todo_trashed_default())
        self.trash_todo_list_script: Mutation[GetTodoListInput, TodoListActionResult] = Mutation(TRASH_TODO_LIST_DEFINITION)
        self.trash_todo_list_script.default(trash_todo_list_trashed_default())
        self.trash_schedule_entry_script: Mutation[GetScheduleEntryInput, ScheduleEntryActionResult] = Mutation(TRASH_SCHEDULE_ENTRY_DEFINITION)
        self.trash_schedule_entry_script.default(trash_schedule_entry_trashed_default())
        self.reposition_todo_script: Mutation[RepositionTodoInput, TodoActionResult] = Mutation(REPOSITION_TODO_DEFINITION)
        self.reposition_todo_script.default(reposition_todo_repositioned_default())
        self.reposition_todo_list_script: Mutation[RepositionTodoListInput, TodoListActionResult] = Mutation(REPOSITION_TODO_LIST_DEFINITION)
        self.reposition_todo_list_script.default(reposition_todo_list_repositioned_default())
        self.update_project_script: Mutation[UpdateProjectInput, Project] = Mutation(UPDATE_PROJECT_DEFINITION)
        self.update_project_script.default(update_project_updated_default())
        self.update_todo_list_script: Mutation[UpdateTodoListInput, TodoList] = Mutation(UPDATE_TODO_LIST_DEFINITION)
        self.update_todo_list_script.default(update_todo_list_updated_default())
        self.update_message_script: Mutation[UpdateMessageInput, Message] = Mutation(UPDATE_MESSAGE_DEFINITION)
        self.update_message_script.default(update_message_updated_default())
        self.publish_message_script: Mutation[GetMessageInput, Message] = Mutation(PUBLISH_MESSAGE_DEFINITION)
        self.publish_message_script.default(publish_message_published_default())
        self.grant_project_access_script: Mutation[ProjectPersonAccessInput, ProjectPersonAccessResult] = Mutation(GRANT_PROJECT_ACCESS_DEFINITION)
        self.grant_project_access_script.default(grant_project_access_granted_default())
        self.revoke_project_access_script: Mutation[ProjectPersonAccessInput, ProjectPersonAccessResult] = Mutation(REVOKE_PROJECT_ACCESS_DEFINITION)
        self.revoke_project_access_script.default(revoke_project_access_revoked_default())
        self.update_todo_script: Mutation[UpdateTodoInput, Todo] = Mutation(UPDATE_TODO_DEFINITION)
        self.update_todo_script.default(update_todo_updated_default())
        self.update_schedule_entry_script: Mutation[UpdateScheduleEntryInput, ScheduleEntry] = Mutation(UPDATE_SCHEDULE_ENTRY_DEFINITION)
        self.update_schedule_entry_script.default(update_schedule_entry_updated_default())
        self.create_project_script: Mutation[CreateProjectInput, Project] = Mutation(CREATE_PROJECT_DEFINITION)
        self.create_project_script.default(create_project_created_default())
        self.create_todo_list_script: Mutation[CreateTodoListInput, TodoList] = Mutation(CREATE_TODO_LIST_DEFINITION)
        self.create_todo_list_script.default(create_todo_list_created_default())
        self.create_todo_script: Mutation[CreateTodoInput, Todo] = Mutation(CREATE_TODO_DEFINITION)
        self.create_todo_script.default(create_todo_created_default())
        self.create_message_script: Mutation[CreateMessageInput, Message] = Mutation(CREATE_MESSAGE_DEFINITION)
        self.create_message_script.default(create_message_created_default())
        self.create_schedule_entry_script: Mutation[CreateScheduleEntryInput, ScheduleEntry] = Mutation(CREATE_SCHEDULE_ENTRY_DEFINITION)
        self.create_schedule_entry_script.default(create_schedule_entry_created_default())
        self.enroll_person_script: Mutation[EnrollPersonInput, EnrollmentResult] = Mutation(ENROLL_PERSON_DEFINITION)
        self.enroll_person_script.default(enroll_person_enrolled_default())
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
            archive_project=self.archive_project_script,
            unarchive_project=self.unarchive_project_script,
            trash_project=self.trash_project_script,
            pin_message=self.pin_message_script,
            unpin_message=self.unpin_message_script,
            trash_message=self.trash_message_script,
            complete_todo=self.complete_todo_script,
            uncomplete_todo=self.uncomplete_todo_script,
            trash_todo=self.trash_todo_script,
            trash_todo_list=self.trash_todo_list_script,
            trash_schedule_entry=self.trash_schedule_entry_script,
            reposition_todo=self.reposition_todo_script,
            reposition_todo_list=self.reposition_todo_list_script,
            update_project=self.update_project_script,
            update_todo_list=self.update_todo_list_script,
            update_message=self.update_message_script,
            publish_message=self.publish_message_script,
            grant_project_access=self.grant_project_access_script,
            revoke_project_access=self.revoke_project_access_script,
            update_todo=self.update_todo_script,
            update_schedule_entry=self.update_schedule_entry_script,
            create_project=self.create_project_script,
            create_todo_list=self.create_todo_list_script,
            create_todo=self.create_todo_script,
            create_message=self.create_message_script,
            create_schedule_entry=self.create_schedule_entry_script,
            enroll_person=self.enroll_person_script,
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
    "archive_project_archived",
    "archive_project_not_found",
    "archive_project_provider_rejected",
    "archive_project_defect",
    "archive_project_retry",
    "archive_project_archived_default",
    "unarchive_project_active",
    "unarchive_project_not_found",
    "unarchive_project_provider_rejected",
    "unarchive_project_defect",
    "unarchive_project_retry",
    "unarchive_project_active_default",
    "trash_project_trashed",
    "trash_project_not_found",
    "trash_project_provider_rejected",
    "trash_project_defect",
    "trash_project_retry",
    "trash_project_trashed_default",
    "pin_message_pinned",
    "pin_message_not_found",
    "pin_message_provider_rejected",
    "pin_message_defect",
    "pin_message_retry",
    "pin_message_pinned_default",
    "unpin_message_unpinned",
    "unpin_message_not_found",
    "unpin_message_provider_rejected",
    "unpin_message_defect",
    "unpin_message_retry",
    "unpin_message_unpinned_default",
    "trash_message_trashed",
    "trash_message_not_found",
    "trash_message_provider_rejected",
    "trash_message_defect",
    "trash_message_retry",
    "trash_message_trashed_default",
    "complete_todo_completed",
    "complete_todo_not_found",
    "complete_todo_provider_rejected",
    "complete_todo_defect",
    "complete_todo_retry",
    "complete_todo_completed_default",
    "uncomplete_todo_active",
    "uncomplete_todo_not_found",
    "uncomplete_todo_provider_rejected",
    "uncomplete_todo_defect",
    "uncomplete_todo_retry",
    "uncomplete_todo_active_default",
    "trash_todo_trashed",
    "trash_todo_not_found",
    "trash_todo_provider_rejected",
    "trash_todo_defect",
    "trash_todo_retry",
    "trash_todo_trashed_default",
    "trash_todo_list_trashed",
    "trash_todo_list_not_found",
    "trash_todo_list_provider_rejected",
    "trash_todo_list_defect",
    "trash_todo_list_retry",
    "trash_todo_list_trashed_default",
    "trash_schedule_entry_trashed",
    "trash_schedule_entry_not_found",
    "trash_schedule_entry_provider_rejected",
    "trash_schedule_entry_defect",
    "trash_schedule_entry_retry",
    "trash_schedule_entry_trashed_default",
    "reposition_todo_repositioned",
    "reposition_todo_not_found",
    "reposition_todo_provider_rejected",
    "reposition_todo_defect",
    "reposition_todo_retry",
    "reposition_todo_repositioned_default",
    "reposition_todo_list_repositioned",
    "reposition_todo_list_not_found",
    "reposition_todo_list_provider_rejected",
    "reposition_todo_list_defect",
    "reposition_todo_list_retry",
    "reposition_todo_list_repositioned_default",
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_invalid_response",
    "update_project_defect",
    "update_project_retry",
    "update_project_updated_default",
    "update_todo_list_updated",
    "update_todo_list_not_found",
    "update_todo_list_provider_rejected",
    "update_todo_list_invalid_response",
    "update_todo_list_defect",
    "update_todo_list_retry",
    "update_todo_list_updated_default",
    "update_message_updated",
    "update_message_not_found",
    "update_message_provider_rejected",
    "update_message_invalid_response",
    "update_message_defect",
    "update_message_retry",
    "update_message_updated_default",
    "publish_message_published",
    "publish_message_not_found",
    "publish_message_provider_rejected",
    "publish_message_invalid_response",
    "publish_message_defect",
    "publish_message_retry",
    "publish_message_published_default",
    "grant_project_access_granted",
    "grant_project_access_not_found",
    "grant_project_access_provider_rejected",
    "grant_project_access_defect",
    "grant_project_access_retry",
    "grant_project_access_granted_default",
    "revoke_project_access_revoked",
    "revoke_project_access_not_found",
    "revoke_project_access_provider_rejected",
    "revoke_project_access_defect",
    "revoke_project_access_retry",
    "revoke_project_access_revoked_default",
    "update_todo_updated",
    "update_todo_not_found",
    "update_todo_provider_rejected",
    "update_todo_invalid_response",
    "update_todo_defect",
    "update_todo_retry",
    "update_todo_updated_default",
    "update_schedule_entry_updated",
    "update_schedule_entry_not_found",
    "update_schedule_entry_provider_rejected",
    "update_schedule_entry_invalid_response",
    "update_schedule_entry_defect",
    "update_schedule_entry_retry",
    "update_schedule_entry_updated_default",
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_defect",
    "create_project_uncertain",
    "create_project_retry",
    "create_project_created_default",
    "create_todo_list_created",
    "create_todo_list_provider_rejected",
    "create_todo_list_defect",
    "create_todo_list_uncertain",
    "create_todo_list_retry",
    "create_todo_list_created_default",
    "create_todo_created",
    "create_todo_provider_rejected",
    "create_todo_defect",
    "create_todo_uncertain",
    "create_todo_retry",
    "create_todo_created_default",
    "create_message_created",
    "create_message_provider_rejected",
    "create_message_defect",
    "create_message_uncertain",
    "create_message_retry",
    "create_message_created_default",
    "create_schedule_entry_created",
    "create_schedule_entry_provider_rejected",
    "create_schedule_entry_defect",
    "create_schedule_entry_uncertain",
    "create_schedule_entry_retry",
    "create_schedule_entry_created_default",
    "enroll_person_enrolled",
    "enroll_person_provider_rejected",
    "enroll_person_defect",
    "enroll_person_uncertain",
    "enroll_person_retry",
    "enroll_person_enrolled_default",
]
