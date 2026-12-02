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

CONNECTOR_ID = "microsoft-azure-blob"
PROVIDER = "microsoft-azure-blob"
LIST_CONTAINERS_OPERATION_ID = "listContainers"
GET_CONTAINER_OPERATION_ID = "getContainer"
CREATE_CONTAINER_OPERATION_ID = "createContainer"
DELETE_CONTAINER_OPERATION_ID = "deleteContainer"
LIST_BLOBS_OPERATION_ID = "listBlobs"
PUT_BLOB_OPERATION_ID = "putBlob"
DELETE_BLOB_OPERATION_ID = "deleteBlob"
GET_BLOB_OPERATION_ID = "getBlob"
ALREADY_EXISTS = "alreadyExists"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
DOWNLOADED = "downloaded"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MISSING = "missing"
PROVIDER_REJECTED = "providerRejected"
STORED = "stored"

LIST_CONTAINERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTAINERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Azure returned one container page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Azure rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Azure returned invalid or oversized XML.", True),
        BranchDefinition(DEFECT, "The marker or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTAINER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTAINER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Azure returned container properties.", False),
        BranchDefinition(MISSING, "The container does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Azure rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Azure returned invalid response metadata.", True),
        BranchDefinition(DEFECT, "The container or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CONTAINER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTAINER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Azure created the named container.", False),
        BranchDefinition(ALREADY_EXISTS, "Azure reports the named container already exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "Azure rejected container creation.", True),
        BranchDefinition(INVALID_RESPONSE, "Azure returned invalid response metadata.", True),
        BranchDefinition(DEFECT, "The container or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTAINER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTAINER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Azure accepted deletion or the container was already missing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Azure rejected container deletion.", True),
        BranchDefinition(DEFECT, "The container or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_BLOBS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BLOBS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Azure returned one blob page.", False),
        BranchDefinition(MISSING, "The container does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Azure rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Azure returned invalid or oversized XML.", True),
        BranchDefinition(DEFECT, "The container or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

PUT_BLOB_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUT_BLOB_OPERATION_ID),
    (
        BranchDefinition(STORED, "Azure stored the complete block blob.", False),
        BranchDefinition(PROVIDER_REJECTED, "Azure rejected the write.", True),
        BranchDefinition(INVALID_RESPONSE, "Azure returned invalid response metadata.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_BLOB_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_BLOB_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Azure accepted the deletion or the blob was already missing.", False),
        BranchDefinition(PROVIDER_REJECTED, "Azure rejected the deletion.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_BLOB_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BLOB_OPERATION_ID),
    (
        BranchDefinition(DOWNLOADED, "Azure returned the complete blob.", False),
        BranchDefinition(MISSING, "The container or blob does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Azure conclusively rejected the download or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Azure returned an oversized body or invalid response metadata.", True),
        BranchDefinition(DEFECT, "The account, container, blob path, endpoint, or key is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
