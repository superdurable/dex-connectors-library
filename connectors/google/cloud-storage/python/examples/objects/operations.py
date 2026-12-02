# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Google Cloud Storage read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_cloud_storage import (
    Bucket,
    BucketsPage,
    Connection,
    CreateBucketInput,
    DeleteBucketInput,
    DeletedBucket,
    DeletedObject,
    DeleteObjectInput,
    GetBucketInput,
    ListBucketsInput,
    Object,
    UpdateBucketLabelsInput,
    UpdateObjectMetadataInput,
    new_create_bucket_step,
    new_delete_bucket_step,
    new_delete_object_step,
    new_get_bucket_step,
    new_list_buckets_step,
    new_update_bucket_labels_step,
    new_update_object_metadata_step,
)

CONNECTION_NAME = "google-cloud-storage"


# dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
# dex:explanation text:"Return the listed result."
class _ListBucketsCompleted(dex.Step[QueryResult[BucketsPage]]):
    def get_step_type(self) -> str:
        return "CloudStorageListBucketsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[BucketsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBucketsFlow(dex.Flow[ListBucketsInput]):
    """List storage buckets in one project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListBucketsCompleted()
        self._operation = new_list_buckets_step(
            step_type="CloudStorageListBuckets",
            step_input_type=ListBucketsInput,
            annotations={
                "groupId": "google-cloud-storage",
                "groupLabel": "Google Cloud Storage",
                "explanation": "List storage buckets in one project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudStorageListBucketsPython"

    def get_steps(self) -> dex.StepList[ListBucketsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
# dex:explanation text:"Return the found result."
class _GetBucketCompleted(dex.Step[QueryResult[Bucket]]):
    def get_step_type(self) -> str:
        return "CloudStorageGetBucketCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Bucket]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetBucketFlow(dex.Flow[GetBucketInput]):
    """Read one bucket's identity and location."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetBucketCompleted()
        self._operation = new_get_bucket_step(
            step_type="CloudStorageGetBucket",
            step_input_type=GetBucketInput,
            annotations={
                "groupId": "google-cloud-storage",
                "groupLabel": "Google Cloud Storage",
                "explanation": "Read one bucket's identity and location.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudStorageGetBucketPython"

    def get_steps(self) -> dex.StepList[GetBucketInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
# dex:explanation text:"Return the created result."
class _CreateBucketCompleted(dex.Step[MutationResult[Bucket]]):
    def get_step_type(self) -> str:
        return "CloudStorageCreateBucketCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Bucket]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateBucketFlow(dex.Flow[CreateBucketInput]):
    """Create a uniquely named bucket."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateBucketCompleted()
        self._operation = new_create_bucket_step(
            step_type="CloudStorageCreateBucket",
            step_input_type=CreateBucketInput,
            annotations={
                "groupId": "google-cloud-storage",
                "groupLabel": "Google Cloud Storage",
                "explanation": "Create a uniquely named bucket.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudStorageCreateBucketPython"

    def get_steps(self) -> dex.StepList[CreateBucketInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
# dex:explanation text:"Return the updated result."
class _UpdateBucketLabelsCompleted(dex.Step[MutationResult[Bucket]]):
    def get_step_type(self) -> str:
        return "CloudStorageUpdateBucketLabelsCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Bucket]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateBucketLabelsFlow(dex.Flow[UpdateBucketLabelsInput]):
    """Update the labels on a bucket."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateBucketLabelsCompleted()
        self._operation = new_update_bucket_labels_step(
            step_type="CloudStorageUpdateBucketLabels",
            step_input_type=UpdateBucketLabelsInput,
            annotations={
                "groupId": "google-cloud-storage",
                "groupLabel": "Google Cloud Storage",
                "explanation": "Update the labels on a bucket.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudStorageUpdateBucketLabelsPython"

    def get_steps(self) -> dex.StepList[UpdateBucketLabelsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
# dex:explanation text:"Return the deleted result."
class _DeleteBucketCompleted(dex.Step[MutationResult[DeletedBucket]]):
    def get_step_type(self) -> str:
        return "CloudStorageDeleteBucketCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedBucket]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteBucketFlow(dex.Flow[DeleteBucketInput]):
    """Delete an empty bucket."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteBucketCompleted()
        self._operation = new_delete_bucket_step(
            step_type="CloudStorageDeleteBucket",
            step_input_type=DeleteBucketInput,
            annotations={
                "groupId": "google-cloud-storage",
                "groupLabel": "Google Cloud Storage",
                "explanation": "Delete an empty bucket.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudStorageDeleteBucketPython"

    def get_steps(self) -> dex.StepList[DeleteBucketInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
# dex:explanation text:"Return the updated result."
class _UpdateObjectMetadataCompleted(dex.Step[MutationResult[Object]]):
    def get_step_type(self) -> str:
        return "CloudStorageUpdateObjectMetadataCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Object]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateObjectMetadataFlow(dex.Flow[UpdateObjectMetadataInput]):
    """Update an object's content type or metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateObjectMetadataCompleted()
        self._operation = new_update_object_metadata_step(
            step_type="CloudStorageUpdateObjectMetadata",
            step_input_type=UpdateObjectMetadataInput,
            annotations={
                "groupId": "google-cloud-storage",
                "groupLabel": "Google Cloud Storage",
                "explanation": "Update an object's content type or metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudStorageUpdateObjectMetadataPython"

    def get_steps(self) -> dex.StepList[UpdateObjectMetadataInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-cloud-storage group-label:"Google Cloud Storage"
# dex:explanation text:"Return the deleted result."
class _DeleteObjectCompleted(dex.Step[MutationResult[DeletedObject]]):
    def get_step_type(self) -> str:
        return "CloudStorageDeleteObjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedObject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteObjectFlow(dex.Flow[DeleteObjectInput]):
    """Delete an object or the selected generation."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteObjectCompleted()
        self._operation = new_delete_object_step(
            step_type="CloudStorageDeleteObject",
            step_input_type=DeleteObjectInput,
            annotations={
                "groupId": "google-cloud-storage",
                "groupLabel": "Google Cloud Storage",
                "explanation": "Delete an object or the selected generation.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudStorageDeleteObjectPython"

    def get_steps(self) -> dex.StepList[DeleteObjectInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
