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

CONNECTOR_ID = "gitlab"
PROVIDER = "gitlab"
CREATE_ISSUE_OPERATION_ID = "createIssue"
CREATE_ISSUE_COMMENT_OPERATION_ID = "createIssueComment"
GET_ISSUE_OPERATION_ID = "getIssue"
EDIT_ISSUE_OPERATION_ID = "editIssue"
LOCK_ISSUE_OPERATION_ID = "lockIssue"
DELETE_ISSUE_OPERATION_ID = "deleteIssue"
GET_PROJECT_OPERATION_ID = "getProject"
LIST_ISSUES_OPERATION_ID = "listIssues"
UPDATE_ISSUE_LABELS_OPERATION_ID = "updateIssueLabels"
CREATE_RELEASE_OPERATION_ID = "createRelease"
GET_RELEASE_OPERATION_ID = "getRelease"
LIST_RELEASES_OPERATION_ID = "listReleases"
UPDATE_RELEASE_OPERATION_ID = "updateRelease"
DELETE_RELEASE_OPERATION_ID = "deleteRelease"
LIST_REPOSITORY_TREE_OPERATION_ID = "listRepositoryTree"
LIST_USER_PROJECTS_OPERATION_ID = "listUserProjects"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
LOCKED = "locked"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CREATE_ISSUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ISSUE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "GitLab created the issue.", False),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the issue.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "An earlier issue creation may have succeeded.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_ISSUE_COMMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ISSUE_COMMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "GitLab created the comment.", False),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the comment.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "An earlier comment creation may have succeeded.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_ISSUE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ISSUE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "GitLab returned the issue.", False),
        BranchDefinition(NOT_FOUND, "The issue does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

EDIT_ISSUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, EDIT_ISSUE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "GitLab updated the issue.", False),
        BranchDefinition(NOT_FOUND, "The issue does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the edit.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LOCK_ISSUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, LOCK_ISSUE_OPERATION_ID),
    (
        BranchDefinition(LOCKED, "GitLab locked the issue.", False),
        BranchDefinition(NOT_FOUND, "The issue does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the lock.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ISSUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ISSUE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "GitLab deleted the issue.", False),
        BranchDefinition(NOT_FOUND, "The issue does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the deletion.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_PROJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Read one GitLab project by numeric ID or namespace path.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ISSUES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ISSUES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List the first page of issues for a GitLab project.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_ISSUE_LABELS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ISSUE_LABELS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Replace one GitLab issue's complete label set; repeating the request is safe.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: a malformed or oversized answer now retries, because replacing the complete label set again is safe.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_RELEASE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_RELEASE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "GitLab created the release.", False),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the release.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "A previous release create may have succeeded.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_RELEASE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RELEASE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "GitLab returned the release.", False),
        BranchDefinition(NOT_FOUND, "No release with this tag is visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_RELEASES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RELEASES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "GitLab returned a release page.", False),
        BranchDefinition(NOT_FOUND, "The project is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_RELEASE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_RELEASE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "GitLab updated the release.", False),
        BranchDefinition(NOT_FOUND, "No release with this tag is visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_RELEASE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_RELEASE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "GitLab deleted the release.", False),
        BranchDefinition(NOT_FOUND, "No release with this tag is visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility; malformed deletion responses now retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_REPOSITORY_TREE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_REPOSITORY_TREE_OPERATION_ID),
    (
        BranchDefinition(LISTED, "GitLab returned repository entries.", False),
        BranchDefinition(NOT_FOUND, "The project or path is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USER_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USER_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "GitLab returned user projects.", False),
        BranchDefinition(NOT_FOUND, "The user is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "GitLab definitively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "GitLab returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
