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

CONNECTOR_ID = "pagerduty"
PROVIDER = "pagerduty"
LIST_INCIDENTS_OPERATION_ID = "listIncidents"
GET_INCIDENT_OPERATION_ID = "getIncident"
LIST_INCIDENT_NOTES_OPERATION_ID = "listIncidentNotes"
LIST_LOG_ENTRIES_OPERATION_ID = "listLogEntries"
GET_LOG_ENTRY_OPERATION_ID = "getLogEntry"
GET_USER_OPERATION_ID = "getUser"
UPDATE_INCIDENT_OPERATION_ID = "updateIncident"
CREATE_INCIDENT_OPERATION_ID = "createIncident"
CREATE_INCIDENT_NOTE_OPERATION_ID = "createIncidentNote"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_INCIDENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INCIDENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "PagerDuty returned the requested result.", False),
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

GET_INCIDENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INCIDENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "PagerDuty returned the requested result.", False),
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

LIST_INCIDENT_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INCIDENT_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "PagerDuty returned incident notes.", False),
        BranchDefinition(NOT_FOUND, "The incident does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "PagerDuty rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "PagerDuty returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The incident ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LOG_ENTRIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LOG_ENTRIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "PagerDuty returned log entries.", False),
        BranchDefinition(PROVIDER_REJECTED, "PagerDuty rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "PagerDuty returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The page request or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_LOG_ENTRY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LOG_ENTRY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "PagerDuty returned the log entry.", False),
        BranchDefinition(NOT_FOUND, "The log entry does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "PagerDuty rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "PagerDuty returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The log entry ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "PagerDuty returned the user.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "PagerDuty rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "PagerDuty returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The user ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_INCIDENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_INCIDENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "PagerDuty returned the updated incident.", False),
        BranchDefinition(NOT_FOUND, "The incident does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "PagerDuty definitively rejected the status change.", True),
        BranchDefinition(INVALID_RESPONSE, "PagerDuty returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The incident ID, status, actor email, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_INCIDENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INCIDENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "PagerDuty returned the created incident.", False),
        BranchDefinition(PROVIDER_REJECTED, "PagerDuty definitively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "The incident may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The service, title, actor email, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_INCIDENT_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INCIDENT_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "PagerDuty returned the created note.", False),
        BranchDefinition(NOT_FOUND, "The incident does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "PagerDuty definitively rejected the note.", True),
        BranchDefinition(UNCERTAIN, "The note may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The incident ID, note, actor email, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
