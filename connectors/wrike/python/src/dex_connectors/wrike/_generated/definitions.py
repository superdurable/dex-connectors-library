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

CONNECTOR_ID = "wrike"
PROVIDER = "wrike"
CREATE_TASK_OPERATION_ID = "createTask"
DELETE_TASK_OPERATION_ID = "deleteTask"
GET_TASK_OPERATION_ID = "getTask"
LIST_TASKS_OPERATION_ID = "listTasks"
UPDATE_TASK_OPERATION_ID = "updateTask"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CREATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TASK_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Wrike created the task.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wrike conclusively rejected the creation.", True),
        BranchDefinition(INVALID_RESPONSE, "Unusable create responses retry within the send cap.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirmation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TASK_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Wrike deleted the task.", False),
        BranchDefinition(NOT_FOUND, "Wrike did not expose the task.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wrike conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Wrike returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_TASK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TASK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Wrike returned the task.", False),
        BranchDefinition(NOT_FOUND, "Wrike did not expose the task.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wrike conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Wrike returned malformed or oversized JSON.", True),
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
        BranchDefinition(FOUND, "Wrike returned a page of tasks.", False),
        BranchDefinition(PROVIDER_REJECTED, "Wrike conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Wrike returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TASK_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Wrike updated the task.", False),
        BranchDefinition(NOT_FOUND, "Wrike did not expose the task.", True),
        BranchDefinition(PROVIDER_REJECTED, "Wrike conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Wrike returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
