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

CONNECTOR_ID = "productboard"
PROVIDER = "productboard"
LIST_FEATURES_OPERATION_ID = "listFeatures"
GET_FEATURE_OPERATION_ID = "getFeature"
CREATE_FEATURE_OPERATION_ID = "createFeature"
RENAME_FEATURE_OPERATION_ID = "renameFeature"
DELETE_FEATURE_OPERATION_ID = "deleteFeature"
LIST_NOTES_OPERATION_ID = "listNotes"
GET_NOTE_OPERATION_ID = "getNote"
CREATE_TEXT_NOTE_OPERATION_ID = "createTextNote"
RENAME_NOTE_OPERATION_ID = "renameNote"
ARCHIVE_NOTE_OPERATION_ID = "archiveNote"
DELETE_NOTE_OPERATION_ID = "deleteNote"
ARCHIVED = "archived"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
RENAMED = "renamed"
UNCERTAIN = "uncertain"

LIST_FEATURES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FEATURES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Productboard returned one feature page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Productboard returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_FEATURE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FEATURE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Productboard returned the feature.", False),
        BranchDefinition(NOT_FOUND, "Productboard did not expose the feature.", True),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Productboard returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The feature ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_FEATURE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FEATURE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Productboard created the feature.", False),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Productboard may have created the feature but its ID is unconfirmed.", True),
        BranchDefinition(DEFECT, "The name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

RENAME_FEATURE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RENAME_FEATURE_OPERATION_ID),
    (
        BranchDefinition(RENAMED, "Productboard renamed the feature.", False),
        BranchDefinition(NOT_FOUND, "Productboard did not expose the feature.", True),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the rename.", True),
        BranchDefinition(INVALID_RESPONSE, "Productboard returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The feature ID, name, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_FEATURE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FEATURE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Productboard deleted the feature.", False),
        BranchDefinition(NOT_FOUND, "Productboard did not expose the feature.", True),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected deletion.", True),
        BranchDefinition(DEFECT, "The feature ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Productboard returned one note page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Productboard returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The page cursor or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_NOTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_NOTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Productboard returned the note.", False),
        BranchDefinition(NOT_FOUND, "Productboard did not expose the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Productboard returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The note ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TEXT_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TEXT_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Productboard created the text note.", False),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the note.", True),
        BranchDefinition(UNCERTAIN, "Productboard may have created the note but its ID is unconfirmed.", True),
        BranchDefinition(DEFECT, "The note input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

RENAME_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RENAME_NOTE_OPERATION_ID),
    (
        BranchDefinition(RENAMED, "Productboard renamed the note.", False),
        BranchDefinition(NOT_FOUND, "Productboard did not expose the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the rename.", True),
        BranchDefinition(INVALID_RESPONSE, "Productboard returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The note ID, name, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

ARCHIVE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ARCHIVE_NOTE_OPERATION_ID),
    (
        BranchDefinition(ARCHIVED, "Productboard archived the note.", False),
        BranchDefinition(NOT_FOUND, "Productboard did not expose the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the archive.", True),
        BranchDefinition(INVALID_RESPONSE, "Productboard returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The note ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_NOTE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Productboard deleted the note.", False),
        BranchDefinition(NOT_FOUND, "Productboard did not expose the note.", True),
        BranchDefinition(PROVIDER_REJECTED, "Productboard conclusively rejected the delete.", True),
        BranchDefinition(DEFECT, "The note ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
