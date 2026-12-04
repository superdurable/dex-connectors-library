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

CONNECTOR_ID = "amplitude"
PROVIDER = "amplitude"
QUERY_CHART_OPERATION_ID = "queryChart"
GET_ACTIVE_USER_COUNTS_OPERATION_ID = "getActiveUserCounts"
GET_USER_ACTIVITY_OPERATION_ID = "getUserActivity"
UNSET_USER_PROPERTY_OPERATION_ID = "unsetUserProperty"
TRACK_EVENT_OPERATION_ID = "trackEvent"
IDENTIFY_USER_OPERATION_ID = "identifyUser"
SEARCH_USERS_OPERATION_ID = "searchUsers"
COUNTED = "counted"
DEFECT = "defect"
FOUND = "found"
IDENTIFIED = "identified"
INVALID_RESPONSE = "invalidResponse"
MISSING = "missing"
PROVIDER_REJECTED = "providerRejected"
SEARCHED = "searched"
TRACKED = "tracked"
UNSET = "unset"

QUERY_CHART_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, QUERY_CHART_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Amplitude returned chart results.", False),
        BranchDefinition(MISSING, "The saved chart does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Amplitude refused the chart query.", True),
        BranchDefinition(INVALID_RESPONSE, "Amplitude returned invalid chart JSON.", True),
        BranchDefinition(DEFECT, "The chart ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ACTIVE_USER_COUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACTIVE_USER_COUNTS_OPERATION_ID),
    (
        BranchDefinition(COUNTED, "Amplitude returned user count series.", False),
        BranchDefinition(PROVIDER_REJECTED, "Amplitude refused the metric query.", True),
        BranchDefinition(INVALID_RESPONSE, "Amplitude returned invalid metric JSON.", True),
        BranchDefinition(DEFECT, "Dates, metric, interval, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USER_ACTIVITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_ACTIVITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Amplitude returned the user's activity summary.", False),
        BranchDefinition(MISSING, "Amplitude has no activity for this user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Amplitude refused the activity read.", True),
        BranchDefinition(INVALID_RESPONSE, "Amplitude returned invalid activity JSON.", True),
        BranchDefinition(DEFECT, "The Amplitude ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UNSET_USER_PROPERTY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNSET_USER_PROPERTY_OPERATION_ID),
    (
        BranchDefinition(UNSET, "Amplitude accepted the property removal.", False),
        BranchDefinition(PROVIDER_REJECTED, "Amplitude conclusively refused the removal.", True),
        BranchDefinition(DEFECT, "The user, property, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

TRACK_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRACK_EVENT_OPERATION_ID),
    (
        BranchDefinition(TRACKED, "Amplitude ingested the event.", False),
        BranchDefinition(PROVIDER_REJECTED, "Amplitude conclusively rejected the event.", True),
        BranchDefinition(DEFECT, "The event or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

IDENTIFY_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, IDENTIFY_USER_OPERATION_ID),
    (
        BranchDefinition(IDENTIFIED, "Amplitude accepted the property replacement.", False),
        BranchDefinition(PROVIDER_REJECTED, "Amplitude conclusively rejected the property update.", True),
        BranchDefinition(DEFECT, "The user, property, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEARCH_USERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_USERS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Amplitude returned matching user IDs, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Amplitude conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Amplitude returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
