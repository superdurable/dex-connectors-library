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

CONNECTOR_ID = "iterable"
PROVIDER = "iterable"
GET_USER_OPERATION_ID = "getUser"
GET_USER_BY_ID_OPERATION_ID = "getUserByID"
TRACK_EVENT_OPERATION_ID = "trackEvent"
SUBSCRIBE_USER_TO_LIST_OPERATION_ID = "subscribeUserToList"
UNSUBSCRIBE_USER_FROM_LIST_OPERATION_ID = "unsubscribeUserFromList"
UPSERT_USER_OPERATION_ID = "upsertUser"
DELETE_USER_OPERATION_ID = "deleteUser"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SUBSCRIBED = "subscribed"
TRACKED = "tracked"
UNSUBSCRIBED = "unsubscribed"
UPDATED = "updated"

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Iterable returned the user.", False),
        BranchDefinition(NOT_FOUND, "Iterable did not expose the user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Iterable conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Iterable returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USER_BY_ID_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_BY_ID_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Iterable returned the user.", False),
        BranchDefinition(NOT_FOUND, "Iterable did not expose the user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Iterable conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Iterable returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

TRACK_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRACK_EVENT_OPERATION_ID),
    (
        BranchDefinition(TRACKED, "Iterable accepted the event.", False),
        BranchDefinition(PROVIDER_REJECTED, "Iterable conclusively rejected the event.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SUBSCRIBE_USER_TO_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SUBSCRIBE_USER_TO_LIST_OPERATION_ID),
    (
        BranchDefinition(SUBSCRIBED, "Iterable accepted the list subscription.", False),
        BranchDefinition(PROVIDER_REJECTED, "Iterable conclusively rejected the subscription.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UNSUBSCRIBE_USER_FROM_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNSUBSCRIBE_USER_FROM_LIST_OPERATION_ID),
    (
        BranchDefinition(UNSUBSCRIBED, "Iterable accepted the list unsubscription.", False),
        BranchDefinition(PROVIDER_REJECTED, "Iterable conclusively rejected the unsubscription.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPSERT_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_USER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Iterable accepted the user update.", False),
        BranchDefinition(PROVIDER_REJECTED, "Iterable conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_USER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Iterable accepted the deletion.", False),
        BranchDefinition(NOT_FOUND, "Iterable did not find the user.", True),
        BranchDefinition(PROVIDER_REJECTED, "Iterable conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
