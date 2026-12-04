# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "mixpanel"
PROVIDER = "mixpanel"
TRACK_EVENT_OPERATION_ID = "trackEvent"
EXPORT_EVENTS_OPERATION_ID = "exportEvents"
QUERY_PROFILES_OPERATION_ID = "queryProfiles"
LIST_SAVED_COHORTS_OPERATION_ID = "listSavedCohorts"
DEFECT = "defect"
EXPORTED = "exported"
IMPORTED = "imported"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
PROVIDER_REJECTED = "providerRejected"
QUERIED = "queried"

TRACK_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRACK_EVENT_OPERATION_ID),
    (
        BranchDefinition(IMPORTED, "Mixpanel accepted the event for ingestion.", False),
        BranchDefinition(PROVIDER_REJECTED, "Mixpanel rejected the event or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: a malformed or oversized import confirmation now retries, because the $insert_id makes a resend safe.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

EXPORT_EVENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, EXPORT_EVENTS_OPERATION_ID),
    (
        BranchDefinition(EXPORTED, "Mixpanel returned raw events, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Mixpanel rejected the export or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Mixpanel returned malformed or oversized JSONL.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

QUERY_PROFILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, QUERY_PROFILES_OPERATION_ID),
    (
        BranchDefinition(QUERIED, "Mixpanel returned matching profile identities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Mixpanel rejected the profile query.", True),
        BranchDefinition(INVALID_RESPONSE, "Mixpanel returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SAVED_COHORTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SAVED_COHORTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Mixpanel returned saved cohorts.", False),
        BranchDefinition(PROVIDER_REJECTED, "Mixpanel rejected the cohort query.", True),
        BranchDefinition(INVALID_RESPONSE, "Mixpanel returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
