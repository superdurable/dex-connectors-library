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

CONNECTOR_ID = "posthog"
PROVIDER = "posthog"
CAPTURE_EVENT_OPERATION_ID = "captureEvent"
CREATE_ALIAS_OPERATION_ID = "createAlias"
IDENTIFY_PERSON_OPERATION_ID = "identifyPerson"
LIST_INSIGHTS_OPERATION_ID = "listInsights"
TRACK_PAGE_VIEW_OPERATION_ID = "trackPageView"
TRACK_SCREEN_VIEW_OPERATION_ID = "trackScreenView"
ACCEPTED = "accepted"
DEFECT = "defect"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
PROVIDER_REJECTED = "providerRejected"
QUOTA_LIMITED = "quotaLimited"

CAPTURE_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CAPTURE_EVENT_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "PostHog accepted the event for processing, without confirming ingestion.", False),
        BranchDefinition(QUOTA_LIMITED, "PostHog reported a billing quota limit and may not ingest the event.", True),
        BranchDefinition(PROVIDER_REJECTED, "PostHog conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local event input or project token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ALIAS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ALIAS_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "PostHog accepted the alias event for processing.", False),
        BranchDefinition(QUOTA_LIMITED, "PostHog reported an event quota limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "PostHog conclusively rejected the alias event.", True),
        BranchDefinition(DEFECT, "Alias input or project token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

IDENTIFY_PERSON_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, IDENTIFY_PERSON_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "PostHog accepted the identify event for processing.", False),
        BranchDefinition(QUOTA_LIMITED, "PostHog reported an event quota limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "PostHog conclusively rejected the identify event.", True),
        BranchDefinition(DEFECT, "Person input or project token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INSIGHTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INSIGHTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "PostHog returned the insight page, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "PostHog denied the query or project access.", True),
        BranchDefinition(INVALID_RESPONSE, "PostHog returned malformed or oversized page JSON.", True),
        BranchDefinition(DEFECT, "Local project ID, page input, or personal API key is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

TRACK_PAGE_VIEW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRACK_PAGE_VIEW_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "PostHog accepted the page view for processing.", False),
        BranchDefinition(QUOTA_LIMITED, "PostHog reported an event quota limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "PostHog conclusively rejected the page view.", True),
        BranchDefinition(DEFECT, "Page view input or project token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

TRACK_SCREEN_VIEW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRACK_SCREEN_VIEW_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "PostHog accepted the screen view for processing.", False),
        BranchDefinition(QUOTA_LIMITED, "PostHog reported an event quota limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "PostHog conclusively rejected the screen view.", True),
        BranchDefinition(DEFECT, "Screen view input or project token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
