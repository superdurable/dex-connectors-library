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

CONNECTOR_ID = "google-cloud-storage"
PROVIDER = "google-cloud-storage"
LIST_BUCKETS_OPERATION_ID = "listBuckets"
GET_BUCKET_OPERATION_ID = "getBucket"
CREATE_BUCKET_OPERATION_ID = "createBucket"
UPDATE_BUCKET_LABELS_OPERATION_ID = "updateBucketLabels"
DELETE_BUCKET_OPERATION_ID = "deleteBucket"
LIST_OBJECTS_OPERATION_ID = "listObjects"
DOWNLOAD_OBJECT_OPERATION_ID = "downloadObject"
UPLOAD_OBJECT_OPERATION_ID = "uploadObject"
UPDATE_OBJECT_METADATA_OPERATION_ID = "updateObjectMetadata"
DELETE_OBJECT_OPERATION_ID = "deleteObject"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
DOWNLOADED = "downloaded"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NAME_TAKEN = "nameTaken"
NOT_FOUND = "notFound"
OBJECT_EXISTS = "objectExists"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"
UPLOADED = "uploaded"

LIST_BUCKETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BUCKETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a bucket page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed bucket JSON.", True),
        BranchDefinition(DEFECT, "Local bucket input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_BUCKET_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_BUCKET_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the bucket.", False),
        BranchDefinition(NOT_FOUND, "The bucket does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed bucket JSON.", True),
        BranchDefinition(DEFECT, "Local bucket input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_BUCKET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_BUCKET_OPERATION_ID),
    (
        BranchDefinition(CREATED, "The requested bucket exists.", False),
        BranchDefinition(NAME_TAKEN, "Kept for compatibility; a conflict without request-specific proof repeats or becomes uncertain.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the creation.", True),
        BranchDefinition(UNCERTAIN, "Google may have created the bucket but its ownership could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local bucket input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_BUCKET_LABELS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_BUCKET_LABELS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Google updated the requested labels.", False),
        BranchDefinition(NOT_FOUND, "The bucket does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the update.", True),
        BranchDefinition(DEFECT, "Local bucket input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_BUCKET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_BUCKET_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The bucket is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the deletion.", True),
        BranchDefinition(DEFECT, "Local bucket input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_OBJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OBJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned an object page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized object JSON.", True),
        BranchDefinition(DEFECT, "Local page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DOWNLOAD_OBJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, DOWNLOAD_OBJECT_OPERATION_ID),
    (
        BranchDefinition(DOWNLOADED, "Google returned the object content.", False),
        BranchDefinition(NOT_FOUND, "The object does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned oversized content or an unsafe redirect.", True),
        BranchDefinition(DEFECT, "Local object input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPLOAD_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPLOAD_OBJECT_OPERATION_ID),
    (
        BranchDefinition(UPLOADED, "The named object now has the requested content.", False),
        BranchDefinition(OBJECT_EXISTS, "An object with different content already exists at that name.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the upload.", True),
        BranchDefinition(DEFECT, "Local upload input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_OBJECT_METADATA_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_OBJECT_METADATA_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Google updated the object metadata.", False),
        BranchDefinition(NOT_FOUND, "The object does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the update.", True),
        BranchDefinition(DEFECT, "Local object input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The object is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the deletion.", True),
        BranchDefinition(DEFECT, "Local object input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
