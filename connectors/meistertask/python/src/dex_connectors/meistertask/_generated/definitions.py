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

CONNECTOR_ID = "meistertask"
PROVIDER = "meistertask"
LIST_CHECKLIST_ITEMS_OPERATION_ID = "listChecklistItems"
GET_CHECKLIST_ITEM_OPERATION_ID = "getChecklistItem"
UPDATE_CHECKLIST_ITEM_OPERATION_ID = "updateChecklistItem"
DELETE_CHECKLIST_ITEM_OPERATION_ID = "deleteChecklistItem"
CREATE_CHECKLIST_ITEM_OPERATION_ID = "createChecklistItem"
LIST_TASK_CHECKLISTS_OPERATION_ID = "listTaskChecklists"
GET_CHECKLIST_OPERATION_ID = "getChecklist"
UPDATE_CHECKLIST_OPERATION_ID = "updateChecklist"
DELETE_CHECKLIST_OPERATION_ID = "deleteChecklist"
CREATE_TASK_CHECKLIST_OPERATION_ID = "createTaskChecklist"
LIST_PROJECT_LABELS_OPERATION_ID = "listProjectLabels"
LIST_TASK_LABELS_OPERATION_ID = "listTaskLabels"
REMOVE_TASK_LABEL_OPERATION_ID = "removeTaskLabel"
ADD_TASK_LABEL_OPERATION_ID = "addTaskLabel"
LIST_COMMENTS_OPERATION_ID = "listComments"
GET_COMMENT_OPERATION_ID = "getComment"
DELETE_COMMENT_OPERATION_ID = "deleteComment"
CREATE_COMMENT_OPERATION_ID = "createComment"
LIST_SECTIONS_OPERATION_ID = "listSections"
GET_SECTION_OPERATION_ID = "getSection"
UPDATE_SECTION_OPERATION_ID = "updateSection"
CREATE_SECTION_OPERATION_ID = "createSection"
LIST_PROJECTS_OPERATION_ID = "listProjects"
GET_PROJECT_OPERATION_ID = "getProject"
UPDATE_PROJECT_OPERATION_ID = "updateProject"
CREATE_PROJECT_OPERATION_ID = "createProject"
LIST_TASKS_OPERATION_ID = "listTasks"
GET_TASK_OPERATION_ID = "getTask"
UPDATE_TASK_OPERATION_ID = "updateTask"
CREATE_TASK_OPERATION_ID = "createTask"
ADDED = "added"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_CHECKLIST_ITEMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CHECKLIST_ITEMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned the checklist item outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHECKLIST_ITEM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHECKLIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "MeisterTask returned the checklist item outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the item.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CHECKLIST_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CHECKLIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "MeisterTask returned the checklist item outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the item.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CHECKLIST_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CHECKLIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(DELETED, "MeisterTask returned the checklist item outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the item.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_CHECKLIST_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CHECKLIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(CREATED, "MeisterTask returned the checklist item outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded; inspect checklist items before manual retry.", True),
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

LIST_TASK_CHECKLISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TASK_CHECKLISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned the checklist outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CHECKLIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHECKLIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "MeisterTask returned the checklist outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the checklist.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CHECKLIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CHECKLIST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "MeisterTask returned the checklist outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the checklist.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CHECKLIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CHECKLIST_OPERATION_ID),
    (
        BranchDefinition(DELETED, "MeisterTask returned the checklist outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the checklist.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_TASK_CHECKLIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TASK_CHECKLIST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "MeisterTask returned the checklist outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded; inspect task checklists before manual retry.", True),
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

LIST_PROJECT_LABELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECT_LABELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned the label outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TASK_LABELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TASK_LABELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned the label outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

REMOVE_TASK_LABEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_TASK_LABEL_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "MeisterTask returned the label outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the attachment.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ADD_TASK_LABEL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_TASK_LABEL_OPERATION_ID),
    (
        BranchDefinition(ADDED, "MeisterTask returned the label outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "Attachment may have succeeded; inspect task labels before manual retry.", True),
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

LIST_COMMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COMMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned the comment outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_COMMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COMMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "MeisterTask returned the comment outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the comment.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_COMMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "MeisterTask returned the comment outcome.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the comment.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_COMMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "MeisterTask returned the comment outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded; inspect task comments before manual retry.", True),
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

LIST_SECTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SECTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned the section.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SECTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SECTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "MeisterTask returned the section.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the section.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_SECTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SECTION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "MeisterTask returned the section.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the section.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_SECTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SECTION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "MeisterTask returned the section.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded; inspect sections before manual retry.", True),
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

LIST_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned the projects.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "MeisterTask returned the project.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the project.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "MeisterTask returned the project.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the project.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(CREATED, "MeisterTask returned the project.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded; inspect projects before manual retry.", True),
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

LIST_TASKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TASKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "MeisterTask returned a page of tasks.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TASK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TASK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "MeisterTask returned the task.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the task.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "MeisterTask returned malformed or oversized JSON.", True),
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
        BranchDefinition(UPDATED, "MeisterTask returned the updated task.", False),
        BranchDefinition(NOT_FOUND, "MeisterTask did not expose the task.", True),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_TASK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TASK_OPERATION_ID),
    (
        BranchDefinition(CREATED, "MeisterTask returned the created task.", False),
        BranchDefinition(PROVIDER_REJECTED, "MeisterTask conclusively rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded; inspect the section before manual retry.", True),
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
