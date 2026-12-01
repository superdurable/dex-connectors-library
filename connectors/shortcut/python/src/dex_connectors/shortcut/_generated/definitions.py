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

CONNECTOR_ID = "shortcut"
PROVIDER = "shortcut"
GET_STORY_OPERATION_ID = "getStory"
SEARCH_STORIES_OPERATION_ID = "searchStories"
CREATE_STORY_OPERATION_ID = "createStory"
UPDATE_STORY_OPERATION_ID = "updateStory"
DELETE_STORY_OPERATION_ID = "deleteStory"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_STORY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_STORY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Shortcut returned the story.", False),
        BranchDefinition(NOT_FOUND, "Shortcut could not find the story.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shortcut conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Shortcut returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_STORIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_STORIES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Shortcut returned a story search page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Shortcut rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Shortcut returned malformed search JSON.", True),
        BranchDefinition(DEFECT, "Search input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_STORY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_STORY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Shortcut created the story.", False),
        BranchDefinition(PROVIDER_REJECTED, "Shortcut rejected the create request.", True),
        BranchDefinition(UNCERTAIN, "The story create outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Story input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_STORY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_STORY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Shortcut updated the story.", False),
        BranchDefinition(NOT_FOUND, "Shortcut did not find the story.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shortcut rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Shortcut returned malformed story JSON.", True),
        BranchDefinition(DEFECT, "Story input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_STORY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_STORY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Shortcut deleted the story.", False),
        BranchDefinition(NOT_FOUND, "Shortcut did not find the story.", True),
        BranchDefinition(PROVIDER_REJECTED, "Shortcut rejected the delete.", True),
        BranchDefinition(DEFECT, "Story ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
