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

CONNECTOR_ID = "dropbox"
PROVIDER = "dropbox"
LIST_FOLDER_OPERATION_ID = "listFolder"
GET_METADATA_OPERATION_ID = "getMetadata"
CONTINUE_FOLDER_OPERATION_ID = "continueFolder"
DOWNLOAD_FILE_OPERATION_ID = "downloadFile"
UPLOAD_FILE_OPERATION_ID = "uploadFile"
SEARCH_FILES_OPERATION_ID = "searchFiles"
ENSURE_FOLDER_OPERATION_ID = "ensureFolder"
DELETE_PATH_OPERATION_ID = "deletePath"
COPY_PATH_OPERATION_ID = "copyPath"
MOVE_PATH_OPERATION_ID = "movePath"
COPIED = "copied"
CURSOR_EXPIRED = "cursorExpired"
DEFECT = "defect"
DELETED = "deleted"
DOWNLOADED = "downloaded"
ENSURED = "ensured"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MOVED = "moved"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
TOO_LARGE = "tooLarge"
UNCERTAIN = "uncertain"
UPLOADED = "uploaded"

LIST_FOLDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FOLDER_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Dropbox returned a folder page.", False),
        BranchDefinition(NOT_FOUND, "Dropbox did not find this folder.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_METADATA_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_METADATA_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Dropbox returned the selected entry.", False),
        BranchDefinition(NOT_FOUND, "Dropbox did not find this path or ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CONTINUE_FOLDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, CONTINUE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Dropbox returned another folder page or change set.", False),
        BranchDefinition(CURSOR_EXPIRED, "Dropbox requires a new listFolder call to reset this cursor.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local cursor or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DOWNLOAD_FILE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, DOWNLOAD_FILE_OPERATION_ID),
    (
        BranchDefinition(DOWNLOADED, "Dropbox returned the selected file content.", False),
        BranchDefinition(NOT_FOUND, "Dropbox did not find this file.", True),
        BranchDefinition(TOO_LARGE, "The file exceeds the configured download limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox returned missing or malformed file metadata.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPLOAD_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPLOAD_FILE_OPERATION_ID),
    (
        BranchDefinition(UPLOADED, "Dropbox stored the replacement file content.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the upload.", True),
        BranchDefinition(INVALID_RESPONSE, "Retained for compatibility and no longer selected: malformed or oversized upload metadata now retries the overwrite.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEARCH_FILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_FILES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Dropbox returned a search page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox returned malformed or oversized search results.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ENSURE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ENSURE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(ENSURED, "Dropbox created the folder or confirmed it already exists.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the folder request.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox returned malformed or oversized folder metadata.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PATH_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PATH_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Dropbox deleted the path or confirmed it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox returned malformed or oversized deletion metadata.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

COPY_PATH_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, COPY_PATH_OPERATION_ID),
    (
        BranchDefinition(COPIED, "Dropbox confirmed the destination entry.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the copy.", True),
        BranchDefinition(UNCERTAIN, "A copy may have completed but its destination cannot be attributed to this call.", True),
        BranchDefinition(DEFECT, "Local paths, credentials, or dispatch checkpoint are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

MOVE_PATH_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, MOVE_PATH_OPERATION_ID),
    (
        BranchDefinition(MOVED, "Dropbox confirmed the destination entry.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox conclusively rejected the move.", True),
        BranchDefinition(UNCERTAIN, "A move may have completed but its destination cannot be attributed to this call.", True),
        BranchDefinition(DEFECT, "Local paths, credentials, or dispatch checkpoint are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
