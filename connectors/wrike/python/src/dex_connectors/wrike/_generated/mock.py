# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateTaskInput, DeleteTaskInput, GetTaskInput, ListTasksInput, TaskPage, TaskStatus, UpdateTaskInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_TASK_DEFINITION, DEFECT, DELETED, DELETE_TASK_DEFINITION, FOUND, GET_TASK_DEFINITION, INVALID_RESPONSE, LIST_TASKS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_TASK_DEFINITION

def create_task_created(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_task_created, '__module__', "dex_connectors.wrike.wrikemock")

def create_task_provider_rejected(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_task_provider_rejected, '__module__', "dex_connectors.wrike.wrikemock")

def create_task_invalid_response(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_task_invalid_response, '__module__', "dex_connectors.wrike.wrikemock")

def create_task_defect(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_task_defect, '__module__', "dex_connectors.wrike.wrikemock")

def create_task_uncertain(value: TaskStatus, failure: Failure) -> Case[TaskStatus]:
    return Case.uncertain(value, failure)

setattr(create_task_uncertain, '__module__', "dex_connectors.wrike.wrikemock")

def create_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskStatus]:
    return Case.retry(failure, after_seconds)

setattr(create_task_retry, '__module__', "dex_connectors.wrike.wrikemock")

def create_task_created_default() -> Case[TaskStatus]:
    return Case.branch_result(CREATED, TaskStatus(id='IEAAAABC', title='Example task', status='Active'))

setattr(create_task_created_default, '__module__', "dex_connectors.wrike.wrikemock")

def delete_task_deleted(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_task_deleted, '__module__', "dex_connectors.wrike.wrikemock")

def delete_task_not_found(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_task_not_found, '__module__', "dex_connectors.wrike.wrikemock")

def delete_task_provider_rejected(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_task_provider_rejected, '__module__', "dex_connectors.wrike.wrikemock")

def delete_task_invalid_response(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_task_invalid_response, '__module__', "dex_connectors.wrike.wrikemock")

def delete_task_defect(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_task_defect, '__module__', "dex_connectors.wrike.wrikemock")

def delete_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskStatus]:
    return Case.retry(failure, after_seconds)

setattr(delete_task_retry, '__module__', "dex_connectors.wrike.wrikemock")

def delete_task_deleted_default() -> Case[TaskStatus]:
    return Case.branch_result(DELETED, TaskStatus(id='IEAAAABC', title='Example task', status='Active'))

setattr(delete_task_deleted_default, '__module__', "dex_connectors.wrike.wrikemock")

def get_task_found(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_task_found, '__module__', "dex_connectors.wrike.wrikemock")

def get_task_not_found(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_not_found, '__module__', "dex_connectors.wrike.wrikemock")

def get_task_provider_rejected(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_provider_rejected, '__module__', "dex_connectors.wrike.wrikemock")

def get_task_invalid_response(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_invalid_response, '__module__', "dex_connectors.wrike.wrikemock")

def get_task_defect(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_defect, '__module__', "dex_connectors.wrike.wrikemock")

def get_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_task_retry, '__module__', "dex_connectors.wrike.wrikemock")

def get_task_found_default() -> Case[TaskStatus]:
    return Case.branch_result(FOUND, TaskStatus(id='IEAAAABC', title='Example task', status='Active'))

setattr(get_task_found_default, '__module__', "dex_connectors.wrike.wrikemock")

def list_tasks_found(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(list_tasks_found, '__module__', "dex_connectors.wrike.wrikemock")

def list_tasks_provider_rejected(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tasks_provider_rejected, '__module__', "dex_connectors.wrike.wrikemock")

def list_tasks_invalid_response(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tasks_invalid_response, '__module__', "dex_connectors.wrike.wrikemock")

def list_tasks_defect(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tasks_defect, '__module__', "dex_connectors.wrike.wrikemock")

def list_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tasks_retry, '__module__', "dex_connectors.wrike.wrikemock")

def list_tasks_found_default() -> Case[TaskPage]:
    return Case.branch_result(FOUND, TaskPage(data=(TaskStatus(id='IEAAAABC', title='Example task', status='Active'),), next_page_token=''))

setattr(list_tasks_found_default, '__module__', "dex_connectors.wrike.wrikemock")

def update_task_updated(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_task_updated, '__module__', "dex_connectors.wrike.wrikemock")

def update_task_not_found(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_task_not_found, '__module__', "dex_connectors.wrike.wrikemock")

def update_task_provider_rejected(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_task_provider_rejected, '__module__', "dex_connectors.wrike.wrikemock")

def update_task_invalid_response(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_task_invalid_response, '__module__', "dex_connectors.wrike.wrikemock")

def update_task_defect(value: TaskStatus, failure: Failure | None = None) -> Case[TaskStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_task_defect, '__module__', "dex_connectors.wrike.wrikemock")

def update_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskStatus]:
    return Case.retry(failure, after_seconds)

setattr(update_task_retry, '__module__', "dex_connectors.wrike.wrikemock")

def update_task_updated_default() -> Case[TaskStatus]:
    return Case.branch_result(UPDATED, TaskStatus(id='IEAAAABC', title='Updated task', status='Active'))

setattr(update_task_updated_default, '__module__', "dex_connectors.wrike.wrikemock")


class Mock:

    def __init__(self, connection_name: str = "wrike") -> None:
        self.create_task_script: Mutation[CreateTaskInput, TaskStatus] = Mutation(CREATE_TASK_DEFINITION)
        self.create_task_script.default(create_task_created_default())
        self.delete_task_script: Mutation[DeleteTaskInput, TaskStatus] = Mutation(DELETE_TASK_DEFINITION)
        self.delete_task_script.default(delete_task_deleted_default())
        self.get_task_script: Query[GetTaskInput, TaskStatus] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_found_default())
        self.list_tasks_script: Query[ListTasksInput, TaskPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_found_default())
        self.update_task_script: Mutation[UpdateTaskInput, TaskStatus] = Mutation(UPDATE_TASK_DEFINITION)
        self.update_task_script.default(update_task_updated_default())
        self._connection = new_connection_with_operations(
            create_task=self.create_task_script,
            delete_task=self.delete_task_script,
            get_task=self.get_task_script,
            list_tasks=self.list_tasks_script,
            update_task=self.update_task_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.wrike.wrikemock")

__all__ = [
    "Mock",
    "create_task_created",
    "create_task_provider_rejected",
    "create_task_invalid_response",
    "create_task_defect",
    "create_task_uncertain",
    "create_task_retry",
    "create_task_created_default",
    "delete_task_deleted",
    "delete_task_not_found",
    "delete_task_provider_rejected",
    "delete_task_invalid_response",
    "delete_task_defect",
    "delete_task_retry",
    "delete_task_deleted_default",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_found_default",
    "list_tasks_found",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_found_default",
    "update_task_updated",
    "update_task_not_found",
    "update_task_provider_rejected",
    "update_task_invalid_response",
    "update_task_defect",
    "update_task_retry",
    "update_task_updated_default",
]
