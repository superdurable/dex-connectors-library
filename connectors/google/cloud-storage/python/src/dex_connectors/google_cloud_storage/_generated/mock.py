# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import Bucket, BucketsPage, CreateBucketInput, DeleteBucketInput, DeleteObjectInput, DeletedBucket, DeletedObject, DownloadObjectInput, DownloadedObject, GetBucketInput, ListBucketsInput, ListObjectsInput, Object, ObjectsPage, UpdateBucketLabelsInput, UpdateObjectMetadataInput, UploadObjectInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_BUCKET_DEFINITION, DEFECT, DELETED, DELETE_BUCKET_DEFINITION, DELETE_OBJECT_DEFINITION, DOWNLOADED, DOWNLOAD_OBJECT_DEFINITION, FOUND, GET_BUCKET_DEFINITION, INVALID_RESPONSE, LISTED, LIST_BUCKETS_DEFINITION, LIST_OBJECTS_DEFINITION, NAME_TAKEN, NOT_FOUND, OBJECT_EXISTS, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_BUCKET_LABELS_DEFINITION, UPDATE_OBJECT_METADATA_DEFINITION, UPLOADED, UPLOAD_OBJECT_DEFINITION

def list_buckets_listed(value: BucketsPage, failure: Failure | None = None) -> Case[BucketsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_buckets_listed, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_buckets_provider_rejected(value: BucketsPage, failure: Failure | None = None) -> Case[BucketsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_buckets_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_buckets_invalid_response(value: BucketsPage, failure: Failure | None = None) -> Case[BucketsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_buckets_invalid_response, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_buckets_defect(value: BucketsPage, failure: Failure | None = None) -> Case[BucketsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_buckets_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_buckets_retry(failure: Failure, after_seconds: float = 0) -> Case[BucketsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_buckets_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_buckets_listed_default() -> Case[BucketsPage]:
    return Case.branch_result(LISTED, BucketsPage(buckets=(Bucket(name='example-bucket', location='US'),), next_page_token=''))

setattr(list_buckets_listed_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def get_bucket_found(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_bucket_found, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def get_bucket_not_found(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_bucket_not_found, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def get_bucket_provider_rejected(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_bucket_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def get_bucket_invalid_response(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_bucket_invalid_response, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def get_bucket_defect(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_bucket_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def get_bucket_retry(failure: Failure, after_seconds: float = 0) -> Case[Bucket]:
    return Case.retry(failure, after_seconds)

setattr(get_bucket_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def get_bucket_found_default() -> Case[Bucket]:
    return Case.branch_result(FOUND, Bucket(name='example-bucket', location='US'))

setattr(get_bucket_found_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def create_bucket_created(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_bucket_created, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def create_bucket_name_taken(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(NAME_TAKEN, value, failure)

setattr(create_bucket_name_taken, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def create_bucket_provider_rejected(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_bucket_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def create_bucket_uncertain(value: Bucket, failure: Failure) -> Case[Bucket]:
    return Case.uncertain(value, failure)

setattr(create_bucket_uncertain, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def create_bucket_defect(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_bucket_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def create_bucket_retry(failure: Failure, after_seconds: float = 0) -> Case[Bucket]:
    return Case.retry(failure, after_seconds)

setattr(create_bucket_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def create_bucket_created_default() -> Case[Bucket]:
    return Case.branch_result(CREATED, Bucket(name='example-bucket', location='US', project_number='123456789'))

setattr(create_bucket_created_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_bucket_labels_updated(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_bucket_labels_updated, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_bucket_labels_not_found(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_bucket_labels_not_found, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_bucket_labels_provider_rejected(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_bucket_labels_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_bucket_labels_defect(value: Bucket, failure: Failure | None = None) -> Case[Bucket]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_bucket_labels_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_bucket_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[Bucket]:
    return Case.retry(failure, after_seconds)

setattr(update_bucket_labels_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_bucket_labels_updated_default() -> Case[Bucket]:
    return Case.branch_result(UPDATED, Bucket(name='example-bucket', location='US'))

setattr(update_bucket_labels_updated_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_bucket_deleted(value: DeletedBucket, failure: Failure | None = None) -> Case[DeletedBucket]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_bucket_deleted, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_bucket_provider_rejected(value: DeletedBucket, failure: Failure | None = None) -> Case[DeletedBucket]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_bucket_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_bucket_defect(value: DeletedBucket, failure: Failure | None = None) -> Case[DeletedBucket]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_bucket_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_bucket_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedBucket]:
    return Case.retry(failure, after_seconds)

setattr(delete_bucket_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_bucket_deleted_default() -> Case[DeletedBucket]:
    return Case.branch_result(DELETED, DeletedBucket(name='example-bucket'))

setattr(delete_bucket_deleted_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_objects_listed(value: ObjectsPage, failure: Failure | None = None) -> Case[ObjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_objects_listed, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_objects_provider_rejected(value: ObjectsPage, failure: Failure | None = None) -> Case[ObjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_objects_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_objects_invalid_response(value: ObjectsPage, failure: Failure | None = None) -> Case[ObjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_objects_invalid_response, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_objects_defect(value: ObjectsPage, failure: Failure | None = None) -> Case[ObjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_objects_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_objects_retry(failure: Failure, after_seconds: float = 0) -> Case[ObjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_objects_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def list_objects_listed_default() -> Case[ObjectsPage]:
    return Case.branch_result(LISTED, ObjectsPage(objects=(Object(name='example.txt', generation='123'),), next_page_token=''))

setattr(list_objects_listed_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def download_object_downloaded(value: DownloadedObject, failure: Failure | None = None) -> Case[DownloadedObject]:
    return Case.branch_result(DOWNLOADED, value, failure)

setattr(download_object_downloaded, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def download_object_not_found(value: DownloadedObject, failure: Failure | None = None) -> Case[DownloadedObject]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(download_object_not_found, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def download_object_provider_rejected(value: DownloadedObject, failure: Failure | None = None) -> Case[DownloadedObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(download_object_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def download_object_invalid_response(value: DownloadedObject, failure: Failure | None = None) -> Case[DownloadedObject]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(download_object_invalid_response, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def download_object_defect(value: DownloadedObject, failure: Failure | None = None) -> Case[DownloadedObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(download_object_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def download_object_retry(failure: Failure, after_seconds: float = 0) -> Case[DownloadedObject]:
    return Case.retry(failure, after_seconds)

setattr(download_object_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def download_object_downloaded_default() -> Case[DownloadedObject]:
    return Case.branch_result(DOWNLOADED, DownloadedObject(content_base64='aGVsbG8=', content_type='text/plain'))

setattr(download_object_downloaded_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def upload_object_uploaded(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(UPLOADED, value, failure)

setattr(upload_object_uploaded, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def upload_object_object_exists(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(OBJECT_EXISTS, value, failure)

setattr(upload_object_object_exists, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def upload_object_provider_rejected(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upload_object_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def upload_object_defect(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upload_object_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def upload_object_retry(failure: Failure, after_seconds: float = 0) -> Case[Object]:
    return Case.retry(failure, after_seconds)

setattr(upload_object_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def upload_object_uploaded_default() -> Case[Object]:
    return Case.branch_result(UPLOADED, Object(name='example.txt', generation='123'))

setattr(upload_object_uploaded_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_object_metadata_updated(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_object_metadata_updated, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_object_metadata_not_found(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_object_metadata_not_found, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_object_metadata_provider_rejected(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_object_metadata_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_object_metadata_defect(value: Object, failure: Failure | None = None) -> Case[Object]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_object_metadata_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_object_metadata_retry(failure: Failure, after_seconds: float = 0) -> Case[Object]:
    return Case.retry(failure, after_seconds)

setattr(update_object_metadata_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def update_object_metadata_updated_default() -> Case[Object]:
    return Case.branch_result(UPDATED, Object(name='example.txt', generation='123'))

setattr(update_object_metadata_updated_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_object_deleted(value: DeletedObject, failure: Failure | None = None) -> Case[DeletedObject]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_object_deleted, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_object_provider_rejected(value: DeletedObject, failure: Failure | None = None) -> Case[DeletedObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_object_provider_rejected, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_object_defect(value: DeletedObject, failure: Failure | None = None) -> Case[DeletedObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_object_defect, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_object_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedObject]:
    return Case.retry(failure, after_seconds)

setattr(delete_object_retry, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

def delete_object_deleted_default() -> Case[DeletedObject]:
    return Case.branch_result(DELETED, DeletedObject(bucket='example-bucket', name='example.txt'))

setattr(delete_object_deleted_default, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")


class Mock:

    def __init__(self, connection_name: str = "google-cloud-storage") -> None:
        self.list_buckets_script: Query[ListBucketsInput, BucketsPage] = Query(LIST_BUCKETS_DEFINITION)
        self.list_buckets_script.default(list_buckets_listed_default())
        self.get_bucket_script: Query[GetBucketInput, Bucket] = Query(GET_BUCKET_DEFINITION)
        self.get_bucket_script.default(get_bucket_found_default())
        self.create_bucket_script: Mutation[CreateBucketInput, Bucket] = Mutation(CREATE_BUCKET_DEFINITION)
        self.create_bucket_script.default(create_bucket_created_default())
        self.update_bucket_labels_script: Mutation[UpdateBucketLabelsInput, Bucket] = Mutation(UPDATE_BUCKET_LABELS_DEFINITION)
        self.update_bucket_labels_script.default(update_bucket_labels_updated_default())
        self.delete_bucket_script: Mutation[DeleteBucketInput, DeletedBucket] = Mutation(DELETE_BUCKET_DEFINITION)
        self.delete_bucket_script.default(delete_bucket_deleted_default())
        self.list_objects_script: Query[ListObjectsInput, ObjectsPage] = Query(LIST_OBJECTS_DEFINITION)
        self.list_objects_script.default(list_objects_listed_default())
        self.download_object_script: Query[DownloadObjectInput, DownloadedObject] = Query(DOWNLOAD_OBJECT_DEFINITION)
        self.download_object_script.default(download_object_downloaded_default())
        self.upload_object_script: Mutation[UploadObjectInput, Object] = Mutation(UPLOAD_OBJECT_DEFINITION)
        self.upload_object_script.default(upload_object_uploaded_default())
        self.update_object_metadata_script: Mutation[UpdateObjectMetadataInput, Object] = Mutation(UPDATE_OBJECT_METADATA_DEFINITION)
        self.update_object_metadata_script.default(update_object_metadata_updated_default())
        self.delete_object_script: Mutation[DeleteObjectInput, DeletedObject] = Mutation(DELETE_OBJECT_DEFINITION)
        self.delete_object_script.default(delete_object_deleted_default())
        self._connection = new_connection_with_operations(
            list_buckets=self.list_buckets_script,
            get_bucket=self.get_bucket_script,
            create_bucket=self.create_bucket_script,
            update_bucket_labels=self.update_bucket_labels_script,
            delete_bucket=self.delete_bucket_script,
            list_objects=self.list_objects_script,
            download_object=self.download_object_script,
            upload_object=self.upload_object_script,
            update_object_metadata=self.update_object_metadata_script,
            delete_object=self.delete_object_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_cloud_storage.cloudstoragemock")

__all__ = [
    "Mock",
    "list_buckets_listed",
    "list_buckets_provider_rejected",
    "list_buckets_invalid_response",
    "list_buckets_defect",
    "list_buckets_retry",
    "list_buckets_listed_default",
    "get_bucket_found",
    "get_bucket_not_found",
    "get_bucket_provider_rejected",
    "get_bucket_invalid_response",
    "get_bucket_defect",
    "get_bucket_retry",
    "get_bucket_found_default",
    "create_bucket_created",
    "create_bucket_name_taken",
    "create_bucket_provider_rejected",
    "create_bucket_uncertain",
    "create_bucket_defect",
    "create_bucket_retry",
    "create_bucket_created_default",
    "update_bucket_labels_updated",
    "update_bucket_labels_not_found",
    "update_bucket_labels_provider_rejected",
    "update_bucket_labels_defect",
    "update_bucket_labels_retry",
    "update_bucket_labels_updated_default",
    "delete_bucket_deleted",
    "delete_bucket_provider_rejected",
    "delete_bucket_defect",
    "delete_bucket_retry",
    "delete_bucket_deleted_default",
    "list_objects_listed",
    "list_objects_provider_rejected",
    "list_objects_invalid_response",
    "list_objects_defect",
    "list_objects_retry",
    "list_objects_listed_default",
    "download_object_downloaded",
    "download_object_not_found",
    "download_object_provider_rejected",
    "download_object_invalid_response",
    "download_object_defect",
    "download_object_retry",
    "download_object_downloaded_default",
    "upload_object_uploaded",
    "upload_object_object_exists",
    "upload_object_provider_rejected",
    "upload_object_defect",
    "upload_object_retry",
    "upload_object_uploaded_default",
    "update_object_metadata_updated",
    "update_object_metadata_not_found",
    "update_object_metadata_provider_rejected",
    "update_object_metadata_defect",
    "update_object_metadata_retry",
    "update_object_metadata_updated_default",
    "delete_object_deleted",
    "delete_object_provider_rejected",
    "delete_object_defect",
    "delete_object_retry",
    "delete_object_deleted_default",
]
