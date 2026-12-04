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

CONNECTOR_ID = "box"
PROVIDER = "box"
CREATE_FOLDER_OPERATION_ID = "createFolder"
COPY_FILE_OPERATION_ID = "copyFile"
COPY_FOLDER_OPERATION_ID = "copyFolder"
UPDATE_FILE_OPERATION_ID = "updateFile"
UPDATE_FOLDER_OPERATION_ID = "updateFolder"
SHARE_FILE_OPERATION_ID = "shareFile"
SHARE_FOLDER_OPERATION_ID = "shareFolder"
CREATE_FILE_OPERATION_ID = "createFile"
DOWNLOAD_FILE_OPERATION_ID = "downloadFile"
UPLOAD_FILE_OPERATION_ID = "uploadFile"
GET_FILE_OPERATION_ID = "getFile"
GET_FOLDER_OPERATION_ID = "getFolder"
LIST_FOLDER_ITEMS_OPERATION_ID = "listFolderItems"
SEARCH_FILES_OPERATION_ID = "searchFiles"
SEARCH_FOLDERS_OPERATION_ID = "searchFolders"
DELETE_FILE_OPERATION_ID = "deleteFile"
DELETE_FOLDER_OPERATION_ID = "deleteFolder"
COPIED = "copied"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
DOWNLOADED = "downloaded"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SHARED = "shared"
TOO_LARGE = "tooLarge"
UNCERTAIN = "uncertain"
UPDATED = "updated"
UPLOADED = "uploaded"

CREATE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Box created or confirmed the folder.", False),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

COPY_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, COPY_FILE_OPERATION_ID),
    (
        BranchDefinition(COPIED, "Box copied or confirmed the file.", False),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected copying.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming the copy.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

COPY_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, COPY_FOLDER_OPERATION_ID),
    (
        BranchDefinition(COPIED, "Box copied or confirmed the folder.", False),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected copying.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming the copy.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_FILE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Box updated the file.", False),
        BranchDefinition(NOT_FOUND, "Box did not find this file.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Box updated the folder.", False),
        BranchDefinition(NOT_FOUND, "Box did not find this folder.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SHARE_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SHARE_FILE_OPERATION_ID),
    (
        BranchDefinition(SHARED, "Box returned the shared file link.", False),
        BranchDefinition(NOT_FOUND, "Box did not find this file.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected sharing.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SHARE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SHARE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(SHARED, "Box returned the shared folder link.", False),
        BranchDefinition(NOT_FOUND, "Box did not find this folder.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected sharing.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FILE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Box created or confirmed the file.", False),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirming creation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DOWNLOAD_FILE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, DOWNLOAD_FILE_OPERATION_ID),
    (
        BranchDefinition(DOWNLOADED, "Box returned the selected file content.", False),
        BranchDefinition(NOT_FOUND, "Box did not find this file or the user lacks access.", True),
        BranchDefinition(TOO_LARGE, "The file exceeds the configured download limit.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box conclusively rejected the download.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned an invalid or oversized response.", True),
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
        BranchDefinition(UPLOADED, "The existing Box file now has the requested content.", False),
        BranchDefinition(NOT_FOUND, "Box did not find the file or the user lacks access.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box conclusively rejected the replacement.", True),
        BranchDefinition(INVALID_RESPONSE, "Retained for compatibility and no longer selected: malformed or oversized file metadata now retries.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_FILE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FILE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Box returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "Box did not find the requested item.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_FOLDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FOLDER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Box returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "Box did not find the requested item.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_FOLDER_ITEMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FOLDER_ITEMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Box returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "Box did not find the requested item.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_FILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_FILES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Box returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_FOLDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_FOLDERS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Box returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FILE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Box returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "Box did not find the requested item.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Box returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "Box did not find the requested item.", True),
        BranchDefinition(PROVIDER_REJECTED, "Box definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Box returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
