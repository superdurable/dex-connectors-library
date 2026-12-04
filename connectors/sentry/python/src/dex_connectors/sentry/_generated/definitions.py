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

CONNECTOR_ID = "sentry"
PROVIDER = "sentry"
CREATE_TEAM_OPERATION_ID = "createTeam"
GET_TEAM_OPERATION_ID = "getTeam"
LIST_TEAMS_OPERATION_ID = "listTeams"
UPDATE_TEAM_OPERATION_ID = "updateTeam"
DELETE_TEAM_OPERATION_ID = "deleteTeam"
CREATE_RELEASE_OPERATION_ID = "createRelease"
GET_RELEASE_OPERATION_ID = "getRelease"
LIST_RELEASES_OPERATION_ID = "listReleases"
UPDATE_RELEASE_OPERATION_ID = "updateRelease"
DELETE_RELEASE_OPERATION_ID = "deleteRelease"
CREATE_PROJECT_OPERATION_ID = "createProject"
ASSIGN_ISSUE_OPERATION_ID = "assignIssue"
DELETE_ISSUE_OPERATION_ID = "deleteIssue"
RENAME_PROJECT_OPERATION_ID = "renameProject"
DELETE_PROJECT_OPERATION_ID = "deleteProject"
LIST_ISSUES_OPERATION_ID = "listIssues"
GET_ISSUE_OPERATION_ID = "getIssue"
UPDATE_ISSUE_STATUS_OPERATION_ID = "updateIssueStatus"
LIST_ISSUE_EVENTS_OPERATION_ID = "listIssueEvents"
GET_ISSUE_EVENT_OPERATION_ID = "getIssueEvent"
LIST_PROJECTS_OPERATION_ID = "listProjects"
GET_PROJECT_OPERATION_ID = "getProject"
LIST_ORGANIZATIONS_OPERATION_ID = "listOrganizations"
CREATE_ORGANIZATION_OPERATION_ID = "createOrganization"
GET_ORGANIZATION_OPERATION_ID = "getOrganization"
UPDATE_ORGANIZATION_OPERATION_ID = "updateOrganization"
UPDATE_ISSUE_OPERATION_ID = "updateIssue"
UPDATE_PROJECT_OPERATION_ID = "updateProject"
LIST_PROJECT_EVENTS_OPERATION_ID = "listProjectEvents"
GET_PROJECT_EVENT_OPERATION_ID = "getProjectEvent"
ASSIGNED = "assigned"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
RENAMED = "renamed"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CREATE_TEAM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TEAM_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Sentry created or confirmed the team.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_TEAM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TEAM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Sentry returned the team.", False),
        BranchDefinition(NOT_FOUND, "The team does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected retrieval.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TEAMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TEAMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Sentry returned the team page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_TEAM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TEAM_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Sentry updated the team.", False),
        BranchDefinition(NOT_FOUND, "The team does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_TEAM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TEAM_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Sentry accepted team deletion.", False),
        BranchDefinition(NOT_FOUND, "The team does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned unexpected deletion content.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Sentry created or confirmed the release.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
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
        BranchDefinition(FOUND, "Sentry returned the release.", False),
        BranchDefinition(NOT_FOUND, "The release does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected retrieval.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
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
        BranchDefinition(LISTED, "Sentry returned the release page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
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
        BranchDefinition(UPDATED, "Sentry updated the release.", False),
        BranchDefinition(NOT_FOUND, "The release does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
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
        BranchDefinition(DELETED, "Sentry accepted release deletion.", False),
        BranchDefinition(NOT_FOUND, "The release does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned unexpected deletion content.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(CREATED, "Sentry created or confirmed the project.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

ASSIGN_ISSUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ASSIGN_ISSUE_OPERATION_ID),
    (
        BranchDefinition(ASSIGNED, "Sentry assigned the issue.", False),
        BranchDefinition(NOT_FOUND, "The issue does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected assignment.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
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
        BranchDefinition(DELETED, "Sentry queued issue deletion.", False),
        BranchDefinition(NOT_FOUND, "The issue does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned unexpected response content.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

RENAME_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RENAME_PROJECT_OPERATION_ID),
    (
        BranchDefinition(RENAMED, "Sentry renamed the project.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the rename.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Sentry queued project deletion.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned unexpected response content.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ISSUES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ISSUES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Sentry returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ISSUE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ISSUE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Sentry returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_ISSUE_STATUS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ISSUE_STATUS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Sentry returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: a malformed or oversized answer now retries, because repeating the absolute status update is safe.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ISSUE_EVENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ISSUE_EVENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Sentry returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ISSUE_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ISSUE_EVENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Sentry returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "Sentry did not find the requested resource.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Sentry returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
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
        BranchDefinition(FOUND, "Sentry returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "Sentry did not find the requested resource.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ORGANIZATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ORGANIZATIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Sentry returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ORGANIZATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Sentry created or confirmed the organization.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_ORGANIZATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Sentry returned the organization.", False),
        BranchDefinition(NOT_FOUND, "The organization does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_ORGANIZATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Sentry updated the organization.", False),
        BranchDefinition(NOT_FOUND, "The organization does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_ISSUE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ISSUE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Sentry updated the issue.", False),
        BranchDefinition(NOT_FOUND, "The issue does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(UPDATED, "Sentry updated the project.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_PROJECT_EVENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECT_EVENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Sentry returned events.", False),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PROJECT_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROJECT_EVENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Sentry returned the event.", False),
        BranchDefinition(NOT_FOUND, "The event does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Sentry definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Sentry returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
