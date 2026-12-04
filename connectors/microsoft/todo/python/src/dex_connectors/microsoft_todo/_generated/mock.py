# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import GetLinkedResourceInput, GetTaskInput, GetTaskListInput, LinkedResource, LinkedResourcesPage, ListLinkedResourcesInput, ListTaskListsInput, ListTasksInput, Task, TaskList, TaskListsPage, TasksPage
from .definitions import CONNECTOR_ID, PROVIDER, DEFECT, GET_LINKED_RESOURCE_DEFINITION, GET_TASK_DEFINITION, GET_TASK_LIST_DEFINITION, INVALID_RESPONSE, LISTED, LIST_LINKED_RESOURCES_DEFINITION, LIST_TASKS_DEFINITION, LIST_TASK_LISTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RETRIEVED

def get_task_list_retrieved(value: TaskList, failure: Failure | None = None) -> Case[TaskList]:
    return Case.branch_result(RETRIEVED, value, failure)

setattr(get_task_list_retrieved, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_list_not_found(value: TaskList, failure: Failure | None = None) -> Case[TaskList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_list_not_found, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_list_provider_rejected(value: TaskList, failure: Failure | None = None) -> Case[TaskList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_list_provider_rejected, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_list_invalid_response(value: TaskList, failure: Failure | None = None) -> Case[TaskList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_list_invalid_response, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_list_defect(value: TaskList, failure: Failure | None = None) -> Case[TaskList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_list_defect, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_list_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskList]:
    return Case.retry(failure, after_seconds)

setattr(get_task_list_retry, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_list_retrieved_default() -> Case[TaskList]:
    return Case.branch_result(RETRIEVED, TaskList(id='sample-list-1', display_name='Tasks'))

setattr(get_task_list_retrieved_default, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_retrieved(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(RETRIEVED, value, failure)

setattr(get_task_retrieved, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_not_found(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_not_found, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_provider_rejected(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_provider_rejected, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_invalid_response(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_invalid_response, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_defect(value: Task, failure: Failure | None = None) -> Case[Task]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_defect, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_retry(failure: Failure, after_seconds: float = 0) -> Case[Task]:
    return Case.retry(failure, after_seconds)

setattr(get_task_retry, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_task_retrieved_default() -> Case[Task]:
    return Case.branch_result(RETRIEVED, Task(id='sample-task-1', title='Review request', status='notStarted'))

setattr(get_task_retrieved_default, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_linked_resources_listed(value: LinkedResourcesPage, failure: Failure | None = None) -> Case[LinkedResourcesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_linked_resources_listed, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_linked_resources_not_found(value: LinkedResourcesPage, failure: Failure | None = None) -> Case[LinkedResourcesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_linked_resources_not_found, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_linked_resources_provider_rejected(value: LinkedResourcesPage, failure: Failure | None = None) -> Case[LinkedResourcesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_linked_resources_provider_rejected, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_linked_resources_invalid_response(value: LinkedResourcesPage, failure: Failure | None = None) -> Case[LinkedResourcesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_linked_resources_invalid_response, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_linked_resources_defect(value: LinkedResourcesPage, failure: Failure | None = None) -> Case[LinkedResourcesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_linked_resources_defect, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_linked_resources_retry(failure: Failure, after_seconds: float = 0) -> Case[LinkedResourcesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_linked_resources_retry, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_linked_resources_listed_default() -> Case[LinkedResourcesPage]:
    return Case.branch_result(LISTED, LinkedResourcesPage(resources=(LinkedResource(id='sample-resource-1', display_name='Source item', application_name='Example', external_id='item-1', web_url='https://example.com/item-1'),)))

setattr(list_linked_resources_listed_default, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_linked_resource_retrieved(value: LinkedResource, failure: Failure | None = None) -> Case[LinkedResource]:
    return Case.branch_result(RETRIEVED, value, failure)

setattr(get_linked_resource_retrieved, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_linked_resource_not_found(value: LinkedResource, failure: Failure | None = None) -> Case[LinkedResource]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_linked_resource_not_found, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_linked_resource_provider_rejected(value: LinkedResource, failure: Failure | None = None) -> Case[LinkedResource]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_linked_resource_provider_rejected, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_linked_resource_invalid_response(value: LinkedResource, failure: Failure | None = None) -> Case[LinkedResource]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_linked_resource_invalid_response, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_linked_resource_defect(value: LinkedResource, failure: Failure | None = None) -> Case[LinkedResource]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_linked_resource_defect, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_linked_resource_retry(failure: Failure, after_seconds: float = 0) -> Case[LinkedResource]:
    return Case.retry(failure, after_seconds)

setattr(get_linked_resource_retry, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def get_linked_resource_retrieved_default() -> Case[LinkedResource]:
    return Case.branch_result(RETRIEVED, LinkedResource(id='sample-resource-1', display_name='Source item', application_name='Example', external_id='item-1', web_url='https://example.com/item-1'))

setattr(get_linked_resource_retrieved_default, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_task_lists_listed(value: TaskListsPage, failure: Failure | None = None) -> Case[TaskListsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_task_lists_listed, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_task_lists_provider_rejected(value: TaskListsPage, failure: Failure | None = None) -> Case[TaskListsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_task_lists_provider_rejected, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_task_lists_invalid_response(value: TaskListsPage, failure: Failure | None = None) -> Case[TaskListsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_task_lists_invalid_response, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_task_lists_defect(value: TaskListsPage, failure: Failure | None = None) -> Case[TaskListsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_task_lists_defect, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_task_lists_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskListsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_task_lists_retry, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_task_lists_listed_default() -> Case[TaskListsPage]:
    return Case.branch_result(LISTED, TaskListsPage(lists=(TaskList(id='sample-list-1', display_name='Tasks'),)))

setattr(list_task_lists_listed_default, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_tasks_listed(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tasks_listed, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_tasks_not_found(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_tasks_not_found, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_tasks_provider_rejected(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tasks_provider_rejected, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_tasks_invalid_response(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tasks_invalid_response, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_tasks_defect(value: TasksPage, failure: Failure | None = None) -> Case[TasksPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tasks_defect, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[TasksPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tasks_retry, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

def list_tasks_listed_default() -> Case[TasksPage]:
    return Case.branch_result(LISTED, TasksPage(tasks=(Task(id='sample-task-1', title='Review request', status='notStarted'),)))

setattr(list_tasks_listed_default, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")


class Mock:

    def __init__(self, connection_name: str = "microsoft-todo") -> None:
        self.get_task_list_script: Query[GetTaskListInput, TaskList] = Query(GET_TASK_LIST_DEFINITION)
        self.get_task_list_script.default(get_task_list_retrieved_default())
        self.get_task_script: Query[GetTaskInput, Task] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_retrieved_default())
        self.list_linked_resources_script: Query[ListLinkedResourcesInput, LinkedResourcesPage] = Query(LIST_LINKED_RESOURCES_DEFINITION)
        self.list_linked_resources_script.default(list_linked_resources_listed_default())
        self.get_linked_resource_script: Query[GetLinkedResourceInput, LinkedResource] = Query(GET_LINKED_RESOURCE_DEFINITION)
        self.get_linked_resource_script.default(get_linked_resource_retrieved_default())
        self.list_task_lists_script: Query[ListTaskListsInput, TaskListsPage] = Query(LIST_TASK_LISTS_DEFINITION)
        self.list_task_lists_script.default(list_task_lists_listed_default())
        self.list_tasks_script: Query[ListTasksInput, TasksPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_listed_default())
        self._connection = new_connection_with_operations(
            get_task_list=self.get_task_list_script,
            get_task=self.get_task_script,
            list_linked_resources=self.list_linked_resources_script,
            get_linked_resource=self.get_linked_resource_script,
            list_task_lists=self.list_task_lists_script,
            list_tasks=self.list_tasks_script,
            reference=ConnectionRef(PROVIDER, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.microsoft_todo.microsoft_todomock")

__all__ = [
    "Mock",
    "get_task_list_retrieved",
    "get_task_list_not_found",
    "get_task_list_provider_rejected",
    "get_task_list_invalid_response",
    "get_task_list_defect",
    "get_task_list_retry",
    "get_task_list_retrieved_default",
    "get_task_retrieved",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_retrieved_default",
    "list_linked_resources_listed",
    "list_linked_resources_not_found",
    "list_linked_resources_provider_rejected",
    "list_linked_resources_invalid_response",
    "list_linked_resources_defect",
    "list_linked_resources_retry",
    "list_linked_resources_listed_default",
    "get_linked_resource_retrieved",
    "get_linked_resource_not_found",
    "get_linked_resource_provider_rejected",
    "get_linked_resource_invalid_response",
    "get_linked_resource_defect",
    "get_linked_resource_retry",
    "get_linked_resource_retrieved_default",
    "list_task_lists_listed",
    "list_task_lists_provider_rejected",
    "list_task_lists_invalid_response",
    "list_task_lists_defect",
    "list_task_lists_retry",
    "list_task_lists_listed_default",
    "list_tasks_listed",
    "list_tasks_not_found",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_listed_default",
]
