# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateProjectInput, CreateTaskInput, DeleteTaskInput, DeleteTaskOutput, GetProjectInput, GetTaskInput, ListProjectsInput, ListTasksInput, ProjectID, ProjectPage, ProjectSummary, TaskPage, TaskSummary, UpdateProjectInput, UpdateTaskInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_PROJECT_DEFINITION, CREATE_TASK_DEFINITION, DEFECT, DELETED, DELETE_TASK_DEFINITION, FOUND, GET_PROJECT_DEFINITION, GET_TASK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_PROJECTS_DEFINITION, LIST_TASKS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_PROJECT_DEFINITION, UPDATE_TASK_DEFINITION

def get_task_found(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_task_found, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_task_not_found(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_task_not_found, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_task_provider_rejected(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_task_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_task_invalid_response(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_task_invalid_response, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_task_defect(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_task_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_task_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_task_found_default() -> Case[TaskSummary]:
    return Case.branch_result(FOUND, TaskSummary(id='12345', name='Review launch', status='pending'))

setattr(get_task_found_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_tasks_listed(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_tasks_listed, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_tasks_provider_rejected(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_tasks_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_tasks_invalid_response(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_tasks_invalid_response, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_tasks_defect(value: TaskPage, failure: Failure | None = None) -> Case[TaskPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_tasks_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_tasks_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskPage]:
    return Case.retry(failure, after_seconds)

setattr(list_tasks_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_tasks_listed_default() -> Case[TaskPage]:
    return Case.branch_result(LISTED, TaskPage(tasks=(TaskSummary(id='12345', name='Review launch', status='pending'),), page=1))

setattr(list_tasks_listed_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_task_created(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_task_created, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_task_provider_rejected(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_task_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_task_uncertain(value: TaskSummary, failure: Failure) -> Case[TaskSummary]:
    return Case.uncertain(value, failure)

setattr(create_task_uncertain, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_task_defect(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_task_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_task_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_task_created_default() -> Case[TaskSummary]:
    return Case.branch_result(CREATED, TaskSummary(id='12345', name='Review launch', status='pending'))

setattr(create_task_created_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_task_updated(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_task_updated, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_task_not_found(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_task_not_found, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_task_provider_rejected(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_task_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_task_invalid_response(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_task_invalid_response, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_task_defect(value: TaskSummary, failure: Failure | None = None) -> Case[TaskSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_task_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_task_retry(failure: Failure, after_seconds: float = 0) -> Case[TaskSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_task_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_task_updated_default() -> Case[TaskSummary]:
    return Case.branch_result(UPDATED, TaskSummary(id='12345', name='Review launch', status='pending'))

setattr(update_task_updated_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def delete_task_deleted(value: DeleteTaskOutput, failure: Failure | None = None) -> Case[DeleteTaskOutput]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_task_deleted, '__module__', "dex_connectors.teamwork.teamworkmock")

def delete_task_provider_rejected(value: DeleteTaskOutput, failure: Failure | None = None) -> Case[DeleteTaskOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_task_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def delete_task_defect(value: DeleteTaskOutput, failure: Failure | None = None) -> Case[DeleteTaskOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_task_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def delete_task_retry(failure: Failure, after_seconds: float = 0) -> Case[DeleteTaskOutput]:
    return Case.retry(failure, after_seconds)

setattr(delete_task_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def delete_task_deleted_default() -> Case[DeleteTaskOutput]:
    return Case.branch_result(DELETED, DeleteTaskOutput(id='12345'))

setattr(delete_task_deleted_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_projects_listed(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_projects_listed, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_projects_provider_rejected(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_projects_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_projects_invalid_response(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_projects_invalid_response, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_projects_defect(value: ProjectPage, failure: Failure | None = None) -> Case[ProjectPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_projects_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectPage]:
    return Case.retry(failure, after_seconds)

setattr(list_projects_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def list_projects_listed_default() -> Case[ProjectPage]:
    return Case.branch_result(LISTED, ProjectPage(projects=(ProjectSummary(id='123', name='Launch', status='active'),), page=1))

setattr(list_projects_listed_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_project_found(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_project_found, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_project_not_found(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_project_not_found, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_project_provider_rejected(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_project_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_project_invalid_response(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_project_invalid_response, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_project_defect(value: ProjectSummary, failure: Failure | None = None) -> Case[ProjectSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_project_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_project_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def get_project_found_default() -> Case[ProjectSummary]:
    return Case.branch_result(FOUND, ProjectSummary(id='123', name='Launch', status='active'))

setattr(get_project_found_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_project_created(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_project_created, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_project_provider_rejected(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_project_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_project_uncertain(value: ProjectID, failure: Failure) -> Case[ProjectID]:
    return Case.uncertain(value, failure)

setattr(create_project_uncertain, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_project_defect(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_project_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectID]:
    return Case.retry(failure, after_seconds)

setattr(create_project_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def create_project_created_default() -> Case[ProjectID]:
    return Case.branch_result(CREATED, ProjectID(id='123'))

setattr(create_project_created_default, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_project_updated(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_project_updated, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_project_not_found(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_project_not_found, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_project_provider_rejected(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_project_provider_rejected, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_project_invalid_response(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_project_invalid_response, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_project_defect(value: ProjectID, failure: Failure | None = None) -> Case[ProjectID]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_project_defect, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_project_retry(failure: Failure, after_seconds: float = 0) -> Case[ProjectID]:
    return Case.retry(failure, after_seconds)

setattr(update_project_retry, '__module__', "dex_connectors.teamwork.teamworkmock")

def update_project_updated_default() -> Case[ProjectID]:
    return Case.branch_result(UPDATED, ProjectID(id='123'))

setattr(update_project_updated_default, '__module__', "dex_connectors.teamwork.teamworkmock")


class Mock:

    def __init__(self, connection_name: str = "teamwork") -> None:
        self.get_task_script: Query[GetTaskInput, TaskSummary] = Query(GET_TASK_DEFINITION)
        self.get_task_script.default(get_task_found_default())
        self.list_tasks_script: Query[ListTasksInput, TaskPage] = Query(LIST_TASKS_DEFINITION)
        self.list_tasks_script.default(list_tasks_listed_default())
        self.create_task_script: Mutation[CreateTaskInput, TaskSummary] = Mutation(CREATE_TASK_DEFINITION)
        self.create_task_script.default(create_task_created_default())
        self.update_task_script: Mutation[UpdateTaskInput, TaskSummary] = Mutation(UPDATE_TASK_DEFINITION)
        self.update_task_script.default(update_task_updated_default())
        self.delete_task_script: Mutation[DeleteTaskInput, DeleteTaskOutput] = Mutation(DELETE_TASK_DEFINITION)
        self.delete_task_script.default(delete_task_deleted_default())
        self.list_projects_script: Query[ListProjectsInput, ProjectPage] = Query(LIST_PROJECTS_DEFINITION)
        self.list_projects_script.default(list_projects_listed_default())
        self.get_project_script: Query[GetProjectInput, ProjectSummary] = Query(GET_PROJECT_DEFINITION)
        self.get_project_script.default(get_project_found_default())
        self.create_project_script: Mutation[CreateProjectInput, ProjectID] = Mutation(CREATE_PROJECT_DEFINITION)
        self.create_project_script.default(create_project_created_default())
        self.update_project_script: Mutation[UpdateProjectInput, ProjectID] = Mutation(UPDATE_PROJECT_DEFINITION)
        self.update_project_script.default(update_project_updated_default())
        self._connection = new_connection_with_operations(
            get_task=self.get_task_script,
            list_tasks=self.list_tasks_script,
            create_task=self.create_task_script,
            update_task=self.update_task_script,
            delete_task=self.delete_task_script,
            list_projects=self.list_projects_script,
            get_project=self.get_project_script,
            create_project=self.create_project_script,
            update_project=self.update_project_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.teamwork.teamworkmock")

__all__ = [
    "Mock",
    "get_task_found",
    "get_task_not_found",
    "get_task_provider_rejected",
    "get_task_invalid_response",
    "get_task_defect",
    "get_task_retry",
    "get_task_found_default",
    "list_tasks_listed",
    "list_tasks_provider_rejected",
    "list_tasks_invalid_response",
    "list_tasks_defect",
    "list_tasks_retry",
    "list_tasks_listed_default",
    "create_task_created",
    "create_task_provider_rejected",
    "create_task_uncertain",
    "create_task_defect",
    "create_task_retry",
    "create_task_created_default",
    "update_task_updated",
    "update_task_not_found",
    "update_task_provider_rejected",
    "update_task_invalid_response",
    "update_task_defect",
    "update_task_retry",
    "update_task_updated_default",
    "delete_task_deleted",
    "delete_task_provider_rejected",
    "delete_task_defect",
    "delete_task_retry",
    "delete_task_deleted_default",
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
    "create_project_created",
    "create_project_provider_rejected",
    "create_project_uncertain",
    "create_project_defect",
    "create_project_retry",
    "create_project_created_default",
    "update_project_updated",
    "update_project_not_found",
    "update_project_provider_rejected",
    "update_project_invalid_response",
    "update_project_defect",
    "update_project_retry",
    "update_project_updated_default",
]
