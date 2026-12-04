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

CONNECTOR_ID = "datadog"
PROVIDER = "datadog"
QUERY_METRICS_OPERATION_ID = "queryMetrics"
LIST_MONITORS_OPERATION_ID = "listMonitors"
GET_MONITOR_OPERATION_ID = "getMonitor"
CREATE_MONITOR_OPERATION_ID = "createMonitor"
UPDATE_MONITOR_OPERATION_ID = "updateMonitor"
DELETE_MONITOR_OPERATION_ID = "deleteMonitor"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
QUERIED = "queried"
UNCERTAIN = "uncertain"
UPDATED = "updated"

QUERY_METRICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, QUERY_METRICS_OPERATION_ID),
    (
        BranchDefinition(QUERIED, "Query Datadog timeseries points over an explicit Unix-second interval.", False),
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

LIST_MONITORS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_MONITORS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of Datadog monitors.", False),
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

GET_MONITOR_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MONITOR_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Datadog returned the monitor.", False),
        BranchDefinition(NOT_FOUND, "Datadog did not expose the monitor.", True),
        BranchDefinition(PROVIDER_REJECTED, "Datadog rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Datadog returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_MONITOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_MONITOR_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Datadog created the monitor and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Datadog definitively rejected creation.", True),
        BranchDefinition(UNCERTAIN, "A monitor may have been created without a confirmed ID after bounded sends.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=2,
)

UPDATE_MONITOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_MONITOR_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Datadog returned the updated monitor.", False),
        BranchDefinition(NOT_FOUND, "Datadog did not expose the monitor.", True),
        BranchDefinition(PROVIDER_REJECTED, "Datadog rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Datadog returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_MONITOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_MONITOR_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Datadog confirmed monitor deletion.", False),
        BranchDefinition(NOT_FOUND, "Datadog did not expose the monitor.", True),
        BranchDefinition(PROVIDER_REJECTED, "Datadog rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Datadog returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
