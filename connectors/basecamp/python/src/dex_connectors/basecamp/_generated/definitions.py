# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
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
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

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
