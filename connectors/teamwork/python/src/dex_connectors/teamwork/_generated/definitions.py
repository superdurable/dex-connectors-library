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

CONNECTOR_ID = "teamwork"
PROVIDER = "teamwork"
GET_TASK_OPERATION_ID = "getTask"
LIST_TASKS_OPERATION_ID = "listTasks"
CREATE_TASK_OPERATION_ID = "createTask"
UPDATE_TASK_OPERATION_ID = "updateTask"
DELETE_TASK_OPERATION_ID = "deleteTask"
LIST_PROJECTS_OPERATION_ID = "listProjects"
GET_PROJECT_OPERATION_ID = "getProject"
CREATE_PROJECT_OPERATION_ID = "createProject"
UPDATE_PROJECT_OPERATION_ID = "updateProject"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_TASK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TASK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Teamwork returned the task.", False),
        BranchDefinition(NOT_FOUND, "Teamwork did not expose the task.", True),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Teamwork returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TASKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TASKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Teamwork returned the task page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Teamwork returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TASK_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Teamwork created the task.", False),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "The create could not be confirmed after the send cap.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TASK_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Teamwork updated the task.", False),
        BranchDefinition(NOT_FOUND, "Teamwork did not expose the task.", True),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Teamwork returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TASK_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Teamwork deleted or had already deleted the task.", False),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the delete.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Teamwork returned the project page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Teamwork returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local page input or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Teamwork returned the project.", False),
        BranchDefinition(NOT_FOUND, "The project is absent or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Teamwork returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local project ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Teamwork created the project.", False),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "The create could not be confirmed after the send cap.", True),
        BranchDefinition(DEFECT, "Local project name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Teamwork updated the project.", False),
        BranchDefinition(NOT_FOUND, "The project is absent or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Teamwork conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Teamwork returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local project input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
