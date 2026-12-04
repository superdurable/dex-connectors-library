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

CONNECTOR_ID = "hootsuite"
PROVIDER = "hootsuite"
LIST_SOCIAL_PROFILES_OPERATION_ID = "listSocialProfiles"
LIST_SCHEDULED_POSTS_OPERATION_ID = "listScheduledPosts"
SCHEDULE_POST_OPERATION_ID = "schedulePost"
GET_MESSAGE_OPERATION_ID = "getMessage"
DELETE_MESSAGE_OPERATION_ID = "deleteMessage"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SCHEDULED = "scheduled"
UNCERTAIN = "uncertain"

LIST_SOCIAL_PROFILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SOCIAL_PROFILES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Hootsuite returned the visible profiles.", False),
        BranchDefinition(PROVIDER_REJECTED, "Hootsuite definitively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Hootsuite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SCHEDULED_POSTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SCHEDULED_POSTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Hootsuite returned one scheduled message page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Hootsuite definitively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Hootsuite returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SCHEDULE_POST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SCHEDULE_POST_OPERATION_ID),
    (
        BranchDefinition(SCHEDULED, "Hootsuite accepted the scheduled message and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Hootsuite definitively rejected the schedule request.", True),
        BranchDefinition(UNCERTAIN, "Hootsuite may have scheduled the message, but the send cap was reached or Hootsuite returned a message ID without a complete confirmation; inspect Planner before resending.", True),
        BranchDefinition(DEFECT, "Local post input, credentials, or dispatch fence is invalid before any send.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_MESSAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Hootsuite returned the outbound message.", False),
        BranchDefinition(NOT_FOUND, "The message ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Hootsuite rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Hootsuite returned unusable message JSON.", True),
        BranchDefinition(DEFECT, "Local message ID or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The message is absent after the delete request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Hootsuite refused deletion in the current message state.", True),
        BranchDefinition(DEFECT, "Local message ID or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
