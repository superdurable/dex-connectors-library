# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListAccountsInput selects a locally bounded page of authorized accounts.
@dataclass(frozen=True, slots=True)
class ListAccountsInput:
    # Offset is the zero-based number of accounts to skip; zero starts at the first account.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Limit is the maximum account count; zero uses 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAccountsInput, '__module__', 'dex_connectors.basecamp.models')


# Account contains the stable account ID and display company.
@dataclass(frozen=True, slots=True)
class Account:
    # ID is the Basecamp account's numeric identifier.
    id: str = ''
    # Company is the Basecamp account's display name.
    company: str = ''


setattr(Account, '__module__', 'dex_connectors.basecamp.models')


# AccountsPage is one offset-based account page.
@dataclass(frozen=True, slots=True)
class AccountsPage:
    # Accounts contains the visible Basecamp accounts.
    accounts: tuple[Account, ...] = ()
    # Offset is the zero-based offset used for this request.
    offset: int = 0
    # Limit is the maximum account count used for this request.
    limit: int = 0
    # Total is the accessible Basecamp account count.
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


AccountsPage.__annotations__['accounts'] = tuple[Account, ...] | None
AccountsPage.__dataclass_fields__['accounts'].type = tuple[Account, ...] | None
setattr(AccountsPage, '__module__', 'dex_connectors.basecamp.models')


# ListProjectsInput identifies the Basecamp account.
@dataclass(frozen=True, slots=True)
class ListProjectsInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(ListProjectsInput, '__module__', 'dex_connectors.basecamp.models')


# Project contains a Basecamp project identity and name.
@dataclass(frozen=True, slots=True)
class Project:
    # ID is the numeric project ID.
    id: str = ''
    # Name is the current project name.
    name: str = ''
    # TodoSetID identifies the project's to-do set from its dock, when present.
    todo_set_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoSetId', 'dex_json_omit_default': True})
    # MessageBoardID identifies the project's message board from its dock, when present.
    message_board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageBoardId', 'dex_json_omit_default': True})
    # ScheduleID identifies the project's calendar from its dock, when present.
    schedule_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduleId', 'dex_json_omit_default': True})


setattr(Project, '__module__', 'dex_connectors.basecamp.models')


# ProjectsPage contains one provider page of active projects.
@dataclass(frozen=True, slots=True)
class ProjectsPage:
    # Projects are the visible projects on this page.
    projects: tuple[Project, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


ProjectsPage.__annotations__['projects'] = tuple[Project, ...] | None
ProjectsPage.__dataclass_fields__['projects'].type = tuple[Project, ...] | None
setattr(ProjectsPage, '__module__', 'dex_connectors.basecamp.models')


# GetProjectInput identifies one project in an account.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ProjectID comes from listProjects.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(GetProjectInput, '__module__', 'dex_connectors.basecamp.models')


# ListScheduleEntriesInput identifies one project calendar.
@dataclass(frozen=True, slots=True)
class ListScheduleEntriesInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ScheduleID comes from getProject's dock.
    schedule_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduleId'})


setattr(ListScheduleEntriesInput, '__module__', 'dex_connectors.basecamp.models')


# ScheduleEntry contains one Basecamp calendar entry.
@dataclass(frozen=True, slots=True)
class ScheduleEntry:
    # ID is the numeric entry ID.
    id: str = ''
    # Summary is the entry title.
    summary: str = ''
    # Description is optional rich text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # StartsAt is an ISO 8601 date-time or all-day date.
    starts_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'startsAt'})
    # EndsAt is an ISO 8601 date-time or all-day date.
    ends_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'endsAt'})
    # AllDay reports whether only dates carry meaning.
    all_day: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'allDay', 'dex_json_omit_default': True})
    # Status is active or drafted.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ScheduleEntry, '__module__', 'dex_connectors.basecamp.models')


# ScheduleEntriesPage contains one provider page of calendar entries.
@dataclass(frozen=True, slots=True)
class ScheduleEntriesPage:
    # Entries are visible calendar entries on this page.
    entries: tuple[ScheduleEntry, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'entries', _replace_nil_slices(self.entries, 1))


ScheduleEntriesPage.__annotations__['entries'] = tuple[ScheduleEntry, ...] | None
ScheduleEntriesPage.__dataclass_fields__['entries'].type = tuple[ScheduleEntry, ...] | None
setattr(ScheduleEntriesPage, '__module__', 'dex_connectors.basecamp.models')


# GetScheduleEntryInput identifies one calendar entry.
@dataclass(frozen=True, slots=True)
class GetScheduleEntryInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # EntryID comes from listScheduleEntries or a Basecamp URL.
    entry_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entryId'})


setattr(GetScheduleEntryInput, '__module__', 'dex_connectors.basecamp.models')


# ListMessagesInput identifies one message board.
@dataclass(frozen=True, slots=True)
class ListMessagesInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # MessageBoardID comes from getProject's dock.
    message_board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageBoardId'})


setattr(ListMessagesInput, '__module__', 'dex_connectors.basecamp.models')


# Message contains one Basecamp message identity and display content.
@dataclass(frozen=True, slots=True)
class Message:
    # ID is the numeric message ID.
    id: str = ''
    # Subject is the message title.
    subject: str = ''
    # Content is provider rich text.
    content: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status is drafted or active.
    status: str = ''


setattr(Message, '__module__', 'dex_connectors.basecamp.models')


# MessagesPage contains one provider page of messages.
@dataclass(frozen=True, slots=True)
class MessagesPage:
    # Messages are active posts on this page.
    messages: tuple[Message, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'messages', _replace_nil_slices(self.messages, 1))


MessagesPage.__annotations__['messages'] = tuple[Message, ...] | None
MessagesPage.__dataclass_fields__['messages'].type = tuple[Message, ...] | None
setattr(MessagesPage, '__module__', 'dex_connectors.basecamp.models')


# GetMessageInput identifies one message.
@dataclass(frozen=True, slots=True)
class GetMessageInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # MessageID comes from listMessages or a Basecamp URL.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(GetMessageInput, '__module__', 'dex_connectors.basecamp.models')


# ListPeopleInput selects one account's people.
@dataclass(frozen=True, slots=True)
class ListPeopleInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(ListPeopleInput, '__module__', 'dex_connectors.basecamp.models')


# Person contains a Basecamp person identity and visible profile fields.
@dataclass(frozen=True, slots=True)
class Person:
    # ID is the numeric person ID.
    id: str = ''
    # Name is the person's display name.
    name: str = ''
    # EmailAddress may be redacted by Basecamp for non-admin callers.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})


setattr(Person, '__module__', 'dex_connectors.basecamp.models')


# PeoplePage contains one provider page of people.
@dataclass(frozen=True, slots=True)
class PeoplePage:
    # People are visible to the authorized identity.
    people: tuple[Person, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'people', _replace_nil_slices(self.people, 1))


PeoplePage.__annotations__['people'] = tuple[Person, ...] | None
PeoplePage.__dataclass_fields__['people'].type = tuple[Person, ...] | None
setattr(PeoplePage, '__module__', 'dex_connectors.basecamp.models')


# ListProjectPeopleInput selects one project's active people.
@dataclass(frozen=True, slots=True)
class ListProjectPeopleInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ProjectID comes from listProjects.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(ListProjectPeopleInput, '__module__', 'dex_connectors.basecamp.models')


# GetPersonInput identifies one person.
@dataclass(frozen=True, slots=True)
class GetPersonInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # PersonID comes from listPeople or project membership.
    person_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'personId'})


setattr(GetPersonInput, '__module__', 'dex_connectors.basecamp.models')


# ListTodoListsInput identifies a to-do set.
@dataclass(frozen=True, slots=True)
class ListTodoListsInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoSetID comes from getProject or the project dock.
    todo_set_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoSetId'})


setattr(ListTodoListsInput, '__module__', 'dex_connectors.basecamp.models')


# TodoList contains one Basecamp to-do list identity and display fields.
@dataclass(frozen=True, slots=True)
class TodoList:
    # ID is the numeric to-do list ID.
    id: str = ''
    # Name is the to-do list title.
    name: str = ''
    # Description is optional rich text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(TodoList, '__module__', 'dex_connectors.basecamp.models')


# TodoListsPage contains one provider page of to-do lists.
@dataclass(frozen=True, slots=True)
class TodoListsPage:
    # TodoLists are the visible lists on this page.
    todo_lists: tuple[TodoList, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'todoLists'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'todo_lists', _replace_nil_slices(self.todo_lists, 1))


TodoListsPage.__annotations__['todo_lists'] = tuple[TodoList, ...] | None
TodoListsPage.__dataclass_fields__['todo_lists'].type = tuple[TodoList, ...] | None
setattr(TodoListsPage, '__module__', 'dex_connectors.basecamp.models')


# GetTodoListInput identifies one to-do list.
@dataclass(frozen=True, slots=True)
class GetTodoListInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoListID comes from listTodoLists or a Basecamp URL.
    todo_list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoListId'})


setattr(GetTodoListInput, '__module__', 'dex_connectors.basecamp.models')


# ListTodosInput identifies a to-do list in an account.
@dataclass(frozen=True, slots=True)
class ListTodosInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoListID comes from the project's to-do set.
    todo_list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoListId'})


setattr(ListTodosInput, '__module__', 'dex_connectors.basecamp.models')


# Todo contains a Basecamp to-do identity and completion state.
@dataclass(frozen=True, slots=True)
class Todo:
    # ID is the numeric to-do ID.
    id: str = ''
    # Content is the to-do title.
    content: str = ''
    # Completed reports whether the to-do is complete.
    completed: bool = False
    # Description is provider rich text for the to-do.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # DueOn is the optional ISO date due date.
    due_on: str = _dataclass_field(default='', metadata={'dex_json_name': 'dueOn', 'dex_json_omit_default': True})
    # StartsOn is the optional ISO start date.
    starts_on: str = _dataclass_field(default='', metadata={'dex_json_name': 'startsOn', 'dex_json_omit_default': True})
    # AssigneeIDs are the people assigned to this to-do.
    assignee_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'assigneeIds', 'dex_json_omit_default': True})
    # CompletionSubscriberIDs are people notified at completion.
    completion_subscriber_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'completionSubscriberIds', 'dex_json_omit_default': True})


setattr(Todo, '__module__', 'dex_connectors.basecamp.models')


# TodosPage contains one provider page of pending to-dos.
@dataclass(frozen=True, slots=True)
class TodosPage:
    # Todos are the visible to-dos on this page.
    todos: tuple[Todo, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'todos', _replace_nil_slices(self.todos, 1))


TodosPage.__annotations__['todos'] = tuple[Todo, ...] | None
TodosPage.__dataclass_fields__['todos'].type = tuple[Todo, ...] | None
setattr(TodosPage, '__module__', 'dex_connectors.basecamp.models')


# GetTodoInput identifies one to-do in an account.
@dataclass(frozen=True, slots=True)
class GetTodoInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoID comes from a to-do list or another Basecamp result.
    todo_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoId'})


setattr(GetTodoInput, '__module__', 'dex_connectors.basecamp.models')


# ProjectActionResult identifies the project and its requested status.
@dataclass(frozen=True, slots=True)
class ProjectActionResult:
    # ProjectID is the selected project.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Status is archived, active, or trashed.
    status: str = ''


setattr(ProjectActionResult, '__module__', 'dex_connectors.basecamp.models')


# MessageActionResult identifies a message and applied state change.
@dataclass(frozen=True, slots=True)
class MessageActionResult:
    # MessageID is the selected message.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # Status names the applied action.
    status: str = ''


setattr(MessageActionResult, '__module__', 'dex_connectors.basecamp.models')


# TodoActionResult identifies the to-do and requested state change.
@dataclass(frozen=True, slots=True)
class TodoActionResult:
    # TodoID is the selected to-do.
    todo_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoId'})
    # Status names the applied action.
    status: str = ''


setattr(TodoActionResult, '__module__', 'dex_connectors.basecamp.models')


# TodoListActionResult identifies the list and applied action.
@dataclass(frozen=True, slots=True)
class TodoListActionResult:
    # TodoListID is the selected to-do list.
    todo_list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoListId'})
    # Status names the applied action.
    status: str = ''


setattr(TodoListActionResult, '__module__', 'dex_connectors.basecamp.models')


# ScheduleEntryActionResult identifies the entry and applied action.
@dataclass(frozen=True, slots=True)
class ScheduleEntryActionResult:
    # EntryID is the selected entry.
    entry_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entryId'})
    # Status names the applied action.
    status: str = ''


setattr(ScheduleEntryActionResult, '__module__', 'dex_connectors.basecamp.models')


# RepositionTodoInput sets one to-do's absolute position and optional new parent.
@dataclass(frozen=True, slots=True)
class RepositionTodoInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoID comes from getTodo or listTodos.
    todo_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoId'})
    # Position is one or greater.
    position: int = 0
    # ParentID is a to-do list or to-do set ID in the same project; blank retains the parent.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId', 'dex_json_omit_default': True})


setattr(RepositionTodoInput, '__module__', 'dex_connectors.basecamp.models')


# RepositionTodoListInput sets a list's one-based position.
@dataclass(frozen=True, slots=True)
class RepositionTodoListInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoListID comes from listTodoLists.
    todo_list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoListId'})
    # Position counts incomplete lists and starts at one.
    position: int = 0


setattr(RepositionTodoListInput, '__module__', 'dex_connectors.basecamp.models')


# UpdateProjectInput replaces the selected project's name and description.
@dataclass(frozen=True, slots=True)
class UpdateProjectInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ProjectID comes from listProjects.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name is the non-blank replacement name.
    name: str = ''
    # Description replaces the existing description; blank clears it.
    description: str = ''


setattr(UpdateProjectInput, '__module__', 'dex_connectors.basecamp.models')


# UpdateTodoListInput replaces the title and description.
@dataclass(frozen=True, slots=True)
class UpdateTodoListInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoListID comes from listTodoLists.
    todo_list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoListId'})
    # Name is the non-blank replacement title.
    name: str = ''
    # Description is replacement rich text; blank clears it.
    description: str = ''


setattr(UpdateTodoListInput, '__module__', 'dex_connectors.basecamp.models')


# UpdateMessageInput replaces a message's subject and content.
@dataclass(frozen=True, slots=True)
class UpdateMessageInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # MessageID comes from listMessages.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # Subject is the non-blank replacement title.
    subject: str = ''
    # Content is replacement rich text; blank clears it.
    content: str = ''


setattr(UpdateMessageInput, '__module__', 'dex_connectors.basecamp.models')


# ProjectPersonAccessInput identifies an existing person and project.
@dataclass(frozen=True, slots=True)
class ProjectPersonAccessInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ProjectID comes from listProjects.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # PersonID comes from listPeople.
    person_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'personId'})


setattr(ProjectPersonAccessInput, '__module__', 'dex_connectors.basecamp.models')


# ProjectPersonAccessResult identifies the requested membership state.
@dataclass(frozen=True, slots=True)
class ProjectPersonAccessResult:
    # ProjectID is the selected project.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # PersonID is the selected person.
    person_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'personId'})
    # Access is granted or revoked.
    access: str = ''


setattr(ProjectPersonAccessResult, '__module__', 'dex_connectors.basecamp.models')


# UpdateTodoInput supplies the complete editable to-do state.
# Passing empty lists clears assignments and subscribers.
@dataclass(frozen=True, slots=True)
class UpdateTodoInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoID comes from getTodo or listTodos.
    todo_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoId'})
    # Content is the replacement title.
    content: str = ''
    # Description is replacement rich text; blank clears it.
    description: str = ''
    # DueOn is an optional YYYY-MM-DD date; blank clears it.
    due_on: str = _dataclass_field(default='', metadata={'dex_json_name': 'dueOn'})
    # StartsOn is an optional YYYY-MM-DD date; blank clears it.
    starts_on: str = _dataclass_field(default='', metadata={'dex_json_name': 'startsOn'})
    # AssigneeIDs is the complete person ID list; an empty list clears it.
    assignee_ids: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'assigneeIds'})
    # CompletionSubscriberIDs is the complete notification list; empty clears it.
    completion_subscriber_ids: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'completionSubscriberIds'})

    def __post_init__(self) -> None:
        if self.assignee_ids is not None:
            object.__setattr__(self, 'assignee_ids', _replace_nil_slices(self.assignee_ids, 1))
        if self.completion_subscriber_ids is not None:
            object.__setattr__(self, 'completion_subscriber_ids', _replace_nil_slices(self.completion_subscriber_ids, 1))


UpdateTodoInput.__annotations__['assignee_ids'] = tuple[str, ...] | None
UpdateTodoInput.__dataclass_fields__['assignee_ids'].type = tuple[str, ...] | None
UpdateTodoInput.__annotations__['completion_subscriber_ids'] = tuple[str, ...] | None
UpdateTodoInput.__dataclass_fields__['completion_subscriber_ids'].type = tuple[str, ...] | None
setattr(UpdateTodoInput, '__module__', 'dex_connectors.basecamp.models')


# UpdateScheduleEntryInput replaces the selected entry's core fields.
@dataclass(frozen=True, slots=True)
class UpdateScheduleEntryInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # EntryID comes from listScheduleEntries.
    entry_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'entryId'})
    # Summary is the non-blank replacement title.
    summary: str = ''
    # Description is replacement rich text; blank clears it.
    description: str = ''
    # StartsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    starts_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'startsAt'})
    # EndsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    ends_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'endsAt'})
    # AllDay treats StartsAt and EndsAt as calendar dates.
    all_day: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'allDay'})
    # Status preserves active or drafted publication state.
    status: str = ''
    # ParticipantIDs replaces the participant list when provided; nil preserves it.
    participant_ids: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'participantIds', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.participant_ids is not None:
            object.__setattr__(self, 'participant_ids', _replace_nil_slices(self.participant_ids, 1))


UpdateScheduleEntryInput.__annotations__['participant_ids'] = tuple[str, ...] | None
UpdateScheduleEntryInput.__dataclass_fields__['participant_ids'].type = tuple[str, ...] | None
setattr(UpdateScheduleEntryInput, '__module__', 'dex_connectors.basecamp.models')


# CreateProjectInput supplies the account, project name, and description.
@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Name is the non-blank project name.
    name: str = ''
    # Description is optional project context.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateProjectInput, '__module__', 'dex_connectors.basecamp.models')


# CreateTodoListInput supplies a to-do set and initial title.
@dataclass(frozen=True, slots=True)
class CreateTodoListInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoSetID comes from getProject.
    todo_set_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoSetId'})
    # Name is the non-blank list title.
    name: str = ''
    # Description is optional rich text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateTodoListInput, '__module__', 'dex_connectors.basecamp.models')


# CreateTodoInput supplies a to-do list and its initial fields.
@dataclass(frozen=True, slots=True)
class CreateTodoInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # TodoListID comes from the project's to-do set.
    todo_list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'todoListId'})
    # Content is a non-blank to-do title.
    content: str = ''
    # Description is optional rich text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # DueOn is an optional YYYY-MM-DD due date.
    due_on: str = _dataclass_field(default='', metadata={'dex_json_name': 'dueOn', 'dex_json_omit_default': True})
    # StartsOn is an optional YYYY-MM-DD start date.
    starts_on: str = _dataclass_field(default='', metadata={'dex_json_name': 'startsOn', 'dex_json_omit_default': True})
    # AssigneeIDs are Basecamp person IDs.
    assignee_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'assigneeIds', 'dex_json_omit_default': True})
    # CompletionSubscriberIDs are people notified on completion.
    completion_subscriber_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'completionSubscriberIds', 'dex_json_omit_default': True})


setattr(CreateTodoInput, '__module__', 'dex_connectors.basecamp.models')


# CreateMessageInput supplies a message board and initial content.
@dataclass(frozen=True, slots=True)
class CreateMessageInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # MessageBoardID comes from getProject.
    message_board_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageBoardId'})
    # Subject is a non-blank title.
    subject: str = ''
    # Content is optional rich text.
    content: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Publish posts immediately when true; false saves a draft without notifying.
    publish: bool = _dataclass_field(default=False, metadata={'dex_json_omit_default': True})
    # SubscriberIDs are notified on publication; nil uses Basecamp's all-project default.
    subscriber_ids: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'subscriberIds', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.subscriber_ids is not None:
            object.__setattr__(self, 'subscriber_ids', _replace_nil_slices(self.subscriber_ids, 1))


CreateMessageInput.__annotations__['subscriber_ids'] = tuple[str, ...] | None
CreateMessageInput.__dataclass_fields__['subscriber_ids'].type = tuple[str, ...] | None
setattr(CreateMessageInput, '__module__', 'dex_connectors.basecamp.models')


# CreateScheduleEntryInput supplies a calendar and interval.
@dataclass(frozen=True, slots=True)
class CreateScheduleEntryInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # ScheduleID comes from getProject.
    schedule_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduleId'})
    # Summary is the non-blank entry title.
    summary: str = ''
    # Description is optional rich text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # StartsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    starts_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'startsAt'})
    # EndsAt is RFC3339, or YYYY-MM-DD when AllDay is true.
    ends_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'endsAt'})
    # AllDay treats StartsAt and EndsAt as calendar dates.
    all_day: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'allDay', 'dex_json_omit_default': True})
    # Draft creates without publishing when true.
    draft: bool = _dataclass_field(default=False, metadata={'dex_json_omit_default': True})
    # ParticipantIDs are Basecamp person IDs.
    participant_ids: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'participantIds', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.participant_ids is not None:
            object.__setattr__(self, 'participant_ids', _replace_nil_slices(self.participant_ids, 1))


CreateScheduleEntryInput.__annotations__['participant_ids'] = tuple[str, ...] | None
CreateScheduleEntryInput.__dataclass_fields__['participant_ids'].type = tuple[str, ...] | None
setattr(CreateScheduleEntryInput, '__module__', 'dex_connectors.basecamp.models')


# EnrollPersonInput invites or re-enrolls a person by email.
@dataclass(frozen=True, slots=True)
class EnrollPersonInput:
    # AccountID comes from listAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Name is the person's non-blank display name.
    name: str = ''
    # EmailAddress is a deliverable email address; it is not a credential.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # ProjectIDs optionally grant visible projects during enrollment.
    project_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'projectIds', 'dex_json_omit_default': True})
    # Notify controls invitation email; nil uses Basecamp's true default.
    notify: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(EnrollPersonInput, '__module__', 'dex_connectors.basecamp.models')


# EnrollmentResult identifies the enrolled person and provider disposition.
@dataclass(frozen=True, slots=True)
class EnrollmentResult:
    # Person is the enrolled or existing account person.
    person: Person = _dataclass_field(default_factory=Person)
    # Status is created or existing.
    status: str = ''


setattr(EnrollmentResult, '__module__', 'dex_connectors.basecamp.models')
