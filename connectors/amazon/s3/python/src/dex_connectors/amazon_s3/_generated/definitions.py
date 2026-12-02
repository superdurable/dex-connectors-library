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

CONNECTOR_ID = "amazon-s3"
PROVIDER = "amazon-s3"
LIST_BUCKETS_OPERATION_ID = "listBuckets"
CREATE_BUCKET_OPERATION_ID = "createBucket"
DELETE_BUCKET_OPERATION_ID = "deleteBucket"
CREATE_FOLDER_OPERATION_ID = "createFolder"
DELETE_FOLDER_OPERATION_ID = "deleteFolder"
LIST_FOLDERS_OPERATION_ID = "listFolders"
LIST_OBJECTS_OPERATION_ID = "listObjects"
HEAD_OBJECT_OPERATION_ID = "headObject"
GET_OBJECT_TEXT_OPERATION_ID = "getObjectText"
GET_OBJECT_BYTES_OPERATION_ID = "getObjectBytes"
PUT_OBJECT_OPERATION_ID = "putObject"
COPY_OBJECT_OPERATION_ID = "copyObject"
DELETE_OBJECT_OPERATION_ID = "deleteObject"
ALREADY_EXISTS = "alreadyExists"
COPIED = "copied"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
READ = "read"
STORED = "stored"
TOO_LARGE = "tooLarge"
UNCERTAIN = "uncertain"
UNSUPPORTED_CONTENT = "unsupportedContent"

LIST_BUCKETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_BUCKETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "S3 returned a page of buckets.", False),
        BranchDefinition(PROVIDER_REJECTED, "S3 conclusively rejected the bucket list.", True),
        BranchDefinition(INVALID_RESPONSE, "S3 returned an invalid or oversized bucket list.", True),
        BranchDefinition(DEFECT, "Local input or configuration is invalid.", True),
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
        BranchDefinition(CREATED, "S3 accepted creation or a previous attempt was confirmed.", False),
        BranchDefinition(PROVIDER_REJECTED, "S3 refused the bucket name or permission.", True),
        BranchDefinition(DEFECT, "The bucket name or connection is invalid.", True),
        BranchDefinition(UNCERTAIN, "Bucket creation may have succeeded but the capped sends could not confirm it.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_BUCKET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_BUCKET_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The empty bucket is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "S3 refused deletion, including when the bucket is not empty.", True),
        BranchDefinition(DEFECT, "The bucket name or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_FOLDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FOLDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "The folder marker was stored.", False),
        BranchDefinition(PROVIDER_REJECTED, "S3 conclusively refused the marker write.", True),
        BranchDefinition(DEFECT, "The bucket or folder prefix is invalid.", True),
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
        BranchDefinition(DELETED, "No current object remains under the prefix.", False),
        BranchDefinition(PROVIDER_REJECTED, "S3 conclusively refused a list or delete.", True),
        BranchDefinition(INVALID_RESPONSE, "S3 returned an invalid or oversized list page.", True),
        BranchDefinition(DEFECT, "The bucket or folder prefix is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_FOLDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FOLDERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One or more child folders or another page exists.", False),
        BranchDefinition(NOT_FOUND, "No child folder matched and no page remains.", True),
        BranchDefinition(PROVIDER_REJECTED, "S3 conclusively refused the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "S3 returned an invalid or oversized page.", True),
        BranchDefinition(DEFECT, "The bucket or prefix is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_OBJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OBJECTS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The page holds objects or common prefixes, or more pages remain.", False),
        BranchDefinition(NOT_FOUND, "No object matched the prefix and no further page remains.", True),
        BranchDefinition(PROVIDER_REJECTED, "The store conclusively rejected the list, such as a missing bucket, a wrong Region, invalid credentials, or missing s3:ListBucket permission.", True),
        BranchDefinition(INVALID_RESPONSE, "The store returned an invalid or oversized list page.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

HEAD_OBJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, HEAD_OBJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The store returned the object's metadata.", False),
        BranchDefinition(NOT_FOUND, "The object, or its bucket, does not exist; a HEAD response cannot say which.", True),
        BranchDefinition(PROVIDER_REJECTED, "The store conclusively rejected the read, such as a wrong Region, invalid credentials, or missing s3:GetObject permission.", True),
        BranchDefinition(INVALID_RESPONSE, "The store returned metadata without a valid size or modification time.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_OBJECT_TEXT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OBJECT_TEXT_OPERATION_ID),
    (
        BranchDefinition(READ, "The object's complete text was read within maxTextBytes.", False),
        BranchDefinition(NOT_FOUND, "The object does not exist.", True),
        BranchDefinition(UNSUPPORTED_CONTENT, "The object's content type is not text, its content is encoded such as gzip, or its bytes are not valid UTF-8 text.", True),
        BranchDefinition(TOO_LARGE, "The object is larger than maxTextBytes.", True),
        BranchDefinition(PROVIDER_REJECTED, "The store conclusively rejected the read, such as a missing bucket, a wrong Region, invalid credentials, or missing s3:GetObject permission.", True),
        BranchDefinition(INVALID_RESPONSE, "The store returned a response without a valid size or with content that contains the connection's credentials.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_OBJECT_BYTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OBJECT_BYTES_OPERATION_ID),
    (
        BranchDefinition(READ, "The complete object fits maxResponseBytes.", False),
        BranchDefinition(NOT_FOUND, "The object does not exist.", True),
        BranchDefinition(TOO_LARGE, "The object exceeds maxResponseBytes.", True),
        BranchDefinition(INVALID_RESPONSE, "S3 returned incomplete or secret-bearing bytes.", True),
        BranchDefinition(PROVIDER_REJECTED, "S3 conclusively refused the read.", True),
        BranchDefinition(DEFECT, "The object location or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

PUT_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUT_OBJECT_OPERATION_ID),
    (
        BranchDefinition(STORED, "The store holds the object this Step execution wrote.", False),
        BranchDefinition(ALREADY_EXISTS, "Create-only mode found an object at the key that this Step execution did not write; nothing was written.", True),
        BranchDefinition(PROVIDER_REJECTED, "The store conclusively rejected the write, such as a missing bucket, a wrong Region, invalid credentials, missing s3:PutObject permission, or a store that does not support create-only writes.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

COPY_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, COPY_OBJECT_OPERATION_ID),
    (
        BranchDefinition(COPIED, "S3 accepted the copy or read-back confirmed an earlier send.", False),
        BranchDefinition(PROVIDER_REJECTED, "S3 conclusively refused the source or destination.", True),
        BranchDefinition(DEFECT, "The object locations or copy metadata are invalid.", True),
        BranchDefinition(UNCERTAIN, "The copy may have succeeded but read-back could not confirm it after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "S3 accepted the deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "S3 conclusively rejected the deletion.", True),
        BranchDefinition(DEFECT, "The object key or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
