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

CONNECTOR_ID = "upstash-redis"
PROVIDER = "upstash-redis"
GET_KEY_OPERATION_ID = "getKey"
SET_KEY_OPERATION_ID = "setKey"
DELETE_KEY_OPERATION_ID = "deleteKey"
LIST_KEYS_OPERATION_ID = "listKeys"
GET_LIST_LENGTH_OPERATION_ID = "getListLength"
GET_INFO_OPERATION_ID = "getInfo"
PUSH_LIST_ITEM_OPERATION_ID = "pushListItem"
PUBLISH_MESSAGE_OPERATION_ID = "publishMessage"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MISSING = "missing"
PROVIDER_REJECTED = "providerRejected"
PUBLISHED = "published"
PUSHED = "pushed"
SET = "set"
UNCERTAIN = "uncertain"

GET_KEY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_KEY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The key exists and has a string value.", False),
        BranchDefinition(MISSING, "The key does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Upstash conclusively rejected the command or token.", True),
        BranchDefinition(INVALID_RESPONSE, "Upstash returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The key, endpoint, or token is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SET_KEY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_KEY_OPERATION_ID),
    (
        BranchDefinition(SET, "The string value was set.", False),
        BranchDefinition(PROVIDER_REJECTED, "Upstash rejected the command.", True),
        BranchDefinition(INVALID_RESPONSE, "Upstash returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The key or value is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_KEY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_KEY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The key is now absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Upstash rejected the command.", True),
        BranchDefinition(INVALID_RESPONSE, "Upstash returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The key is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_KEYS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_KEYS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Matching key names were returned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Upstash rejected the command.", True),
        BranchDefinition(INVALID_RESPONSE, "Upstash returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The pattern is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_LIST_LENGTH_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LIST_LENGTH_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The list length was returned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Upstash rejected the command.", True),
        BranchDefinition(INVALID_RESPONSE, "Upstash returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The key is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INFO_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INFO_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Redis server information was returned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Upstash rejected the command.", True),
        BranchDefinition(INVALID_RESPONSE, "Upstash returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The connection token is unavailable.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

PUSH_LIST_ITEM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUSH_LIST_ITEM_OPERATION_ID),
    (
        BranchDefinition(PUSHED, "The item was pushed onto the list.", False),
        BranchDefinition(PROVIDER_REJECTED, "Upstash rejected the command.", True),
        BranchDefinition(UNCERTAIN, "The push may have succeeded but could not be confirmed.", True),
        BranchDefinition(DEFECT, "The key, value, or direction is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

PUBLISH_MESSAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_MESSAGE_OPERATION_ID),
    (
        BranchDefinition(PUBLISHED, "The message was published.", False),
        BranchDefinition(PROVIDER_REJECTED, "Upstash rejected the command.", True),
        BranchDefinition(UNCERTAIN, "Publication may have succeeded but could not be confirmed.", True),
        BranchDefinition(DEFECT, "The channel or message is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
