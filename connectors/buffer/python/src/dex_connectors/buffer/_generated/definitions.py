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

CONNECTOR_ID = "buffer"
PROVIDER = "buffer"
CREATE_IDEA_OPERATION_ID = "createIdea"
LIST_IDEAS_OPERATION_ID = "listIdeas"
LIST_ORGANIZATIONS_OPERATION_ID = "listOrganizations"
LIST_CHANNELS_OPERATION_ID = "listChannels"
GET_POST_OPERATION_ID = "getPost"
LIST_POSTS_OPERATION_ID = "listPosts"
CREATE_POST_OPERATION_ID = "createPost"
CREATE_SCHEDULED_POST_OPERATION_ID = "createScheduledPost"
PUBLISH_POST_NOW_OPERATION_ID = "publishPostNow"
EDIT_POST_OPERATION_ID = "editPost"
DELETE_POST_OPERATION_ID = "deletePost"
GET_CHANNEL_OPERATION_ID = "getChannel"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CREATE_IDEA_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_IDEA_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Buffer created the idea.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the idea.", True),
        BranchDefinition(UNCERTAIN, "An idea may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_IDEAS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_IDEAS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Buffer returned one idea page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer rejected idea listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned an invalid idea page.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Buffer completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CHANNELS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CHANNELS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Buffer completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_POST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_POST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Buffer completed the operation.", False),
        BranchDefinition(NOT_FOUND, "Buffer did not find the post.", True),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_POSTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_POSTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Buffer completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_POST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_POST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Buffer completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the request.", True),
        BranchDefinition(UNCERTAIN, "A post may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_SCHEDULED_POST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SCHEDULED_POST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Buffer scheduled the post.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the post.", True),
        BranchDefinition(UNCERTAIN, "A scheduled post may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

PUBLISH_POST_NOW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUBLISH_POST_NOW_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Buffer accepted the post for immediate publishing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the post.", True),
        BranchDefinition(UNCERTAIN, "A post may have been published but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

EDIT_POST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, EDIT_POST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Buffer completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_POST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_POST_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Buffer completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Buffer conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CHANNEL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CHANNEL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Buffer returned the channel.", False),
        BranchDefinition(NOT_FOUND, "Buffer did not expose a channel for this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Buffer returned a definite GraphQL or HTTP rejection.", True),
        BranchDefinition(INVALID_RESPONSE, "Buffer returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
