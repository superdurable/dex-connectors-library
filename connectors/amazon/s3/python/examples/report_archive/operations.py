# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Amazon S3 bucket, folder, and object Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.amazon_s3 import (
    Connection,
    CopiedObject,
    CopyObjectInput,
    CreateBucketInput,
    CreatedBucket,
    CreatedFolder,
    CreateFolderInput,
    DeleteBucketInput,
    DeletedBucket,
    DeletedFolder,
    DeletedObject,
    DeleteFolderInput,
    DeleteObjectInput,
    GetObjectBytesInput,
    ListBucketsInput,
    ListBucketsOutput,
    ListFoldersInput,
    ListFoldersOutput,
    ObjectBytes,
    new_copy_object_step,
    new_create_bucket_step,
    new_create_folder_step,
    new_delete_bucket_step,
    new_delete_folder_step,
    new_delete_object_step,
    new_get_object_bytes_step,
    new_list_buckets_step,
    new_list_folders_step,
)

CONNECTION_NAME = "amazon-s3-report-archive"


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the listed result."
class _ListBucketsCompleted(dex.Step[QueryResult[ListBucketsOutput]]):
    def get_step_type(self) -> str:
        return "AmazonS3ListBucketsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListBucketsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBucketsFlow(dex.Flow[ListBucketsInput]):
    """List one bounded page of buckets owned by the signing account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListBucketsCompleted()
        self._operation = new_list_buckets_step(
            step_type="AmazonS3ListBuckets",
            step_input_type=ListBucketsInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "List one bounded page of buckets owned by the signing account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3ListBucketsPython"

    def get_steps(self) -> dex.StepList[ListBucketsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the deleted result."
class _DeleteBucketCompleted(dex.Step[MutationResult[DeletedBucket]]):
    def get_step_type(self) -> str:
        return "AmazonS3DeleteBucketCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedBucket]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteBucketFlow(dex.Flow[DeleteBucketInput]):
    """Delete an empty bucket. An already absent bucket is considered deleted."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteBucketCompleted()
        self._operation = new_delete_bucket_step(
            step_type="AmazonS3DeleteBucket",
            step_input_type=DeleteBucketInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "Delete an empty bucket. An already absent bucket is considered deleted.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3DeleteBucketPython"

    def get_steps(self) -> dex.StepList[DeleteBucketInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the created result."
class _CreateFolderCompleted(dex.Step[MutationResult[CreatedFolder]]):
    def get_step_type(self) -> str:
        return "AmazonS3CreateFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedFolder]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateFolderFlow(dex.Flow[CreateFolderInput]):
    """Create or replace a zero-byte folder marker at a key ending in a slash."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateFolderCompleted()
        self._operation = new_create_folder_step(
            step_type="AmazonS3CreateFolder",
            step_input_type=CreateFolderInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "Create or replace a zero-byte folder marker at a key ending in a slash.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3CreateFolderPython"

    def get_steps(self) -> dex.StepList[CreateFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the deleted result."
class _DeleteFolderCompleted(dex.Step[MutationResult[DeletedFolder]]):
    def get_step_type(self) -> str:
        return "AmazonS3DeleteFolderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedFolder]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFolderFlow(dex.Flow[DeleteFolderInput]):
    """Delete current objects beneath one folder prefix in bounded pages."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFolderCompleted()
        self._operation = new_delete_folder_step(
            step_type="AmazonS3DeleteFolder",
            step_input_type=DeleteFolderInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "Delete current objects beneath one folder prefix in bounded pages.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3DeleteFolderPython"

    def get_steps(self) -> dex.StepList[DeleteFolderInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the listed result."
class _ListFoldersCompleted(dex.Step[QueryResult[ListFoldersOutput]]):
    def get_step_type(self) -> str:
        return "AmazonS3ListFoldersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListFoldersOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListFoldersFlow(dex.Flow[ListFoldersInput]):
    """List one page of immediate child folders."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListFoldersCompleted()
        self._operation = new_list_folders_step(
            step_type="AmazonS3ListFolders",
            step_input_type=ListFoldersInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "List one page of immediate child folders.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3ListFoldersPython"

    def get_steps(self) -> dex.StepList[ListFoldersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the read result."
class _GetObjectBytesCompleted(dex.Step[QueryResult[ObjectBytes]]):
    def get_step_type(self) -> str:
        return "AmazonS3GetObjectBytesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ObjectBytes]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetObjectBytesFlow(dex.Flow[GetObjectBytesInput]):
    """Read one bounded object as base64-encoded bytes."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetObjectBytesCompleted()
        self._operation = new_get_object_bytes_step(
            step_type="AmazonS3GetObjectBytes",
            step_input_type=GetObjectBytesInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "Read one bounded object as base64-encoded bytes.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            read=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3GetObjectBytesPython"

    def get_steps(self) -> dex.StepList[GetObjectBytesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the deleted result."
class _DeleteObjectCompleted(dex.Step[MutationResult[DeletedObject]]):
    def get_step_type(self) -> str:
        return "AmazonS3DeleteObjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedObject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteObjectFlow(dex.Flow[DeleteObjectInput]):
    """Delete the current object at one key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteObjectCompleted()
        self._operation = new_delete_object_step(
            step_type="AmazonS3DeleteObject",
            step_input_type=DeleteObjectInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "Delete the current object at one key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3DeleteObjectPython"

    def get_steps(self) -> dex.StepList[DeleteObjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the created result."
class _CreateBucketCompleted(dex.Step[MutationResult[CreatedBucket]]):
    def get_step_type(self) -> str:
        return "AmazonS3CreateBucketCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedBucket]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateBucketFlow(dex.Flow[CreateBucketInput]):
    """Create a bucket in the connection Region with bounded sends."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateBucketCompleted()
        self._operation = new_create_bucket_step(
            step_type="AmazonS3CreateBucket",
            step_input_type=CreateBucketInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "Create a bucket in the connection Region with bounded sends.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3CreateBucketPython"

    def get_steps(self) -> dex.StepList[CreateBucketInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:s3 group-label:"Amazon S3"
# dex:explanation text:"Return the copied result."
class _CopyObjectCompleted(dex.Step[MutationResult[CopiedObject]]):
    def get_step_type(self) -> str:
        return "AmazonS3CopyObjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CopiedObject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CopyObjectFlow(dex.Flow[CopyObjectInput]):
    """Copy an object and confirm an ambiguous result at the destination."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CopyObjectCompleted()
        self._operation = new_copy_object_step(
            step_type="AmazonS3CopyObject",
            step_input_type=CopyObjectInput,
            annotations={
                "groupId": "s3",
                "groupLabel": "Amazon S3",
                "explanation": "Copy an object and confirm an ambiguous result at the destination.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            copied=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AmazonS3CopyObjectPython"

    def get_steps(self) -> dex.StepList[CopyObjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
