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

CONNECTOR_ID = "wordpress"
PROVIDER = "wordpress"
CREATE_POST_OPERATION_ID = "createPost"
GET_POST_OPERATION_ID = "getPost"
LIST_POSTS_OPERATION_ID = "listPosts"
UPDATE_POST_OPERATION_ID = "updatePost"
DELETE_POST_OPERATION_ID = "deletePost"
CREATE_PAGE_OPERATION_ID = "createPage"
GET_PAGE_OPERATION_ID = "getPage"
LIST_PAGES_OPERATION_ID = "listPages"
UPDATE_PAGE_OPERATION_ID = "updatePage"
DELETE_PAGE_OPERATION_ID = "deletePage"
GET_USER_OPERATION_ID = "getUser"
LIST_USERS_OPERATION_ID = "listUsers"
UPDATE_USER_OPERATION_ID = "updateUser"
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

CREATE_POST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_POST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "WordPress created the post and returned its numeric ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the new post.", True),
        BranchDefinition(UNCERTAIN, "WordPress may have created the post, but the send cap was reached, a resend was refused or found invalid credentials, or WordPress accepted it without a complete confirmation; inspect Posts before creating another.", True),
        BranchDefinition(DEFECT, "Local post input, connection credentials, or dispatch fence is invalid before any send.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_POST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_POST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "WordPress returned the published post.", False),
        BranchDefinition(NOT_FOUND, "The post is missing or not visible to this connection.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the post lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized post data.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "WordPress returned one post page, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the post list.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized post-page data.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_POST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_POST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "WordPress updated the post.", False),
        BranchDefinition(NOT_FOUND, "The post was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(DELETED, "WordPress deleted the post.", False),
        BranchDefinition(NOT_FOUND, "The post was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_PAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PAGE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "WordPress created the page.", False),
        BranchDefinition(NOT_FOUND, "The page was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Unusable create confirmations retry within the send cap.", True),
        BranchDefinition(UNCERTAIN, "The capped create outcome could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_PAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "WordPress found the page.", False),
        BranchDefinition(NOT_FOUND, "The page was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "WordPress listed the page.", False),
        BranchDefinition(NOT_FOUND, "The page was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_PAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PAGE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "WordPress updated the page.", False),
        BranchDefinition(NOT_FOUND, "The page was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PAGE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "WordPress deleted the page.", False),
        BranchDefinition(NOT_FOUND, "The page was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "WordPress found the user.", False),
        BranchDefinition(NOT_FOUND, "The user was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "WordPress listed the user.", False),
        BranchDefinition(NOT_FOUND, "The user was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_USER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "WordPress updated the user.", False),
        BranchDefinition(NOT_FOUND, "The user was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "WordPress conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "WordPress returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
