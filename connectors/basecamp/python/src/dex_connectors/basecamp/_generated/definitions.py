# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "basecamp"
PROVIDER = "basecamp"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
LIST_PROJECTS_OPERATION_ID = "listProjects"
GET_PROJECT_OPERATION_ID = "getProject"
LIST_SCHEDULE_ENTRIES_OPERATION_ID = "listScheduleEntries"
GET_SCHEDULE_ENTRY_OPERATION_ID = "getScheduleEntry"
LIST_MESSAGES_OPERATION_ID = "listMessages"
GET_MESSAGE_OPERATION_ID = "getMessage"
LIST_PEOPLE_OPERATION_ID = "listPeople"
LIST_PROJECT_PEOPLE_OPERATION_ID = "listProjectPeople"
GET_PERSON_OPERATION_ID = "getPerson"
LIST_TODO_LISTS_OPERATION_ID = "listTodoLists"
GET_TODO_LIST_OPERATION_ID = "getTodoList"
LIST_TODOS_OPERATION_ID = "listTodos"
GET_TODO_OPERATION_ID = "getTodo"
ARCHIVE_PROJECT_OPERATION_ID = "archiveProject"
UNARCHIVE_PROJECT_OPERATION_ID = "unarchiveProject"
TRASH_PROJECT_OPERATION_ID = "trashProject"
PIN_MESSAGE_OPERATION_ID = "pinMessage"
UNPIN_MESSAGE_OPERATION_ID = "unpinMessage"
TRASH_MESSAGE_OPERATION_ID = "trashMessage"
COMPLETE_TODO_OPERATION_ID = "completeTodo"
UNCOMPLETE_TODO_OPERATION_ID = "uncompleteTodo"
TRASH_TODO_OPERATION_ID = "trashTodo"
TRASH_TODO_LIST_OPERATION_ID = "trashTodoList"
TRASH_SCHEDULE_ENTRY_OPERATION_ID = "trashScheduleEntry"
REPOSITION_TODO_OPERATION_ID = "repositionTodo"
REPOSITION_TODO_LIST_OPERATION_ID = "repositionTodoList"
UPDATE_PROJECT_OPERATION_ID = "updateProject"
UPDATE_TODO_LIST_OPERATION_ID = "updateTodoList"
UPDATE_MESSAGE_OPERATION_ID = "updateMessage"
PUBLISH_MESSAGE_OPERATION_ID = "publishMessage"
GRANT_PROJECT_ACCESS_OPERATION_ID = "grantProjectAccess"
REVOKE_PROJECT_ACCESS_OPERATION_ID = "revokeProjectAccess"
UPDATE_TODO_OPERATION_ID = "updateTodo"
UPDATE_SCHEDULE_ENTRY_OPERATION_ID = "updateScheduleEntry"
CREATE_PROJECT_OPERATION_ID = "createProject"
CREATE_TODO_LIST_OPERATION_ID = "createTodoList"
CREATE_TODO_OPERATION_ID = "createTodo"
CREATE_MESSAGE_OPERATION_ID = "createMessage"
CREATE_SCHEDULE_ENTRY_OPERATION_ID = "createScheduleEntry"
ENROLL_PERSON_OPERATION_ID = "enrollPerson"
ACTIVE = "active"
ARCHIVED = "archived"
COMPLETED = "completed"
CREATED = "created"
DEFECT = "defect"
ENROLLED = "enrolled"
FOUND = "found"
GRANTED = "granted"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PINNED = "pinned"
PROVIDER_REJECTED = "providerRejected"
PUBLISHED = "published"
REPOSITIONED = "repositioned"
REVOKED = "revoked"
TRASHED = "trashed"
UNCERTAIN = "uncertain"
UNPINNED = "unpinned"
UPDATED = "updated"

LIST_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned accessible account identities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned malformed or oversized account JSON.", True),
        BranchDefinition(DEFECT, "Local page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned the projects.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned malformed or oversized project JSON.", True),
        BranchDefinition(DEFECT, "Account ID or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PROJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Basecamp returned the project.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned malformed or oversized project JSON.", True),
        BranchDefinition(DEFECT, "IDs or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SCHEDULE_ENTRIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SCHEDULE_ENTRIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid schedule JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SCHEDULE_ENTRY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SCHEDULE_ENTRY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The schedule entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid schedule JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_MESSAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_MESSAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid message JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_MESSAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid message JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PEOPLE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PEOPLE_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid person JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PROJECT_PEOPLE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECT_PEOPLE_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid person JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PERSON_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PERSON_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The requested person or project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid person JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TODO_LISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TODO_LISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid to-do list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TODO_LIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TODO_LIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The to-do list does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid to-do list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TODOS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TODOS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Basecamp returned the to-dos.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned malformed or oversized to-do JSON.", True),
        BranchDefinition(DEFECT, "IDs or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TODO_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TODO_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Basecamp returned the to-do.", False),
        BranchDefinition(NOT_FOUND, "The to-do does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned malformed or oversized to-do JSON.", True),
        BranchDefinition(DEFECT, "IDs or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ARCHIVE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ARCHIVE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(ARCHIVED, "Basecamp archived the project.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected archiving.", True),
        BranchDefinition(DEFECT, "IDs or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNARCHIVE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNARCHIVE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(ACTIVE, "Basecamp restored the project.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected restoring.", True),
        BranchDefinition(DEFECT, "IDs or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TRASH_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRASH_PROJECT_OPERATION_ID),
    (
        BranchDefinition(TRASHED, "Basecamp trashed the project.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected trashing.", True),
        BranchDefinition(DEFECT, "IDs or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

PIN_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PIN_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(PINNED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNPIN_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNPIN_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(UNPINNED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TRASH_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRASH_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(TRASHED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

COMPLETE_TODO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, COMPLETE_TODO_OPERATION_ID),
    (
        BranchDefinition(COMPLETED, "Basecamp applied the request.", False),
        BranchDefinition(NOT_FOUND, "The to-do does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected completion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNCOMPLETE_TODO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNCOMPLETE_TODO_OPERATION_ID),
    (
        BranchDefinition(ACTIVE, "Basecamp applied the request.", False),
        BranchDefinition(NOT_FOUND, "The to-do does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected reopening.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TRASH_TODO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRASH_TODO_OPERATION_ID),
    (
        BranchDefinition(TRASHED, "Basecamp applied the request.", False),
        BranchDefinition(NOT_FOUND, "The to-do does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected trashing.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TRASH_TODO_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRASH_TODO_LIST_OPERATION_ID),
    (
        BranchDefinition(TRASHED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The to-do list does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TRASH_SCHEDULE_ENTRY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRASH_SCHEDULE_ENTRY_OPERATION_ID),
    (
        BranchDefinition(TRASHED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The schedule entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REPOSITION_TODO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REPOSITION_TODO_OPERATION_ID),
    (
        BranchDefinition(REPOSITIONED, "Basecamp applied the request.", False),
        BranchDefinition(NOT_FOUND, "The to-do does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected repositioning.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REPOSITION_TODO_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REPOSITION_TODO_LIST_OPERATION_ID),
    (
        BranchDefinition(REPOSITIONED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The to-do list does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Basecamp updated the project.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned unusable project JSON.", True),
        BranchDefinition(DEFECT, "Project input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TODO_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TODO_LIST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The to-do list does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid to-do list JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid message JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

PUBLISH_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(PUBLISHED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The message does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid message JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GRANT_PROJECT_ACCESS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, GRANT_PROJECT_ACCESS_OPERATION_ID),
    (
        BranchDefinition(GRANTED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The requested person or project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REVOKE_PROJECT_ACCESS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REVOKE_PROJECT_ACCESS_OPERATION_ID),
    (
        BranchDefinition(REVOKED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The requested person or project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TODO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TODO_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Basecamp applied the request.", False),
        BranchDefinition(NOT_FOUND, "The to-do does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected replacement.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid to-do JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_SCHEDULE_ENTRY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SCHEDULE_ENTRY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Basecamp returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The schedule entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Basecamp returned invalid schedule JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Basecamp created the project.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp conclusively rejected creation.", True),
        BranchDefinition(DEFECT, "Project input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_TODO_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TODO_LIST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Creation cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_TODO_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TODO_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Basecamp applied the request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected creation.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Creation cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Creation cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_SCHEDULE_ENTRY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SCHEDULE_ENTRY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Creation cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

ENROLL_PERSON_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ENROLL_PERSON_OPERATION_ID),
    (
        BranchDefinition(ENROLLED, "Basecamp returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Basecamp rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "Enrollment cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
