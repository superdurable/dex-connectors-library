# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import BucketSummary, CopiedObject, CopyObjectInput, CreateBucketInput, CreateFolderInput, CreatedBucket, CreatedFolder, DeleteBucketInput, DeleteFolderInput, DeleteObjectInput, DeletedBucket, DeletedFolder, DeletedObject, GetObjectBytesInput, GetObjectTextInput, HeadObjectInput, ListBucketsInput, ListBucketsOutput, ListFoldersInput, ListFoldersOutput, ListObjectsInput, ListObjectsOutput, ObjectBytes, ObjectMetadata, ObjectSummary, ObjectText, PutObjectInput, StoredObject
from .definitions import CONNECTOR_ID, ALREADY_EXISTS, COPIED, COPY_OBJECT_DEFINITION, CREATED, CREATE_BUCKET_DEFINITION, CREATE_FOLDER_DEFINITION, DEFECT, DELETED, DELETE_BUCKET_DEFINITION, DELETE_FOLDER_DEFINITION, DELETE_OBJECT_DEFINITION, FOUND, GET_OBJECT_BYTES_DEFINITION, GET_OBJECT_TEXT_DEFINITION, HEAD_OBJECT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_BUCKETS_DEFINITION, LIST_FOLDERS_DEFINITION, LIST_OBJECTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PUT_OBJECT_DEFINITION, READ, STORED, TOO_LARGE, UNCERTAIN, UNSUPPORTED_CONTENT

def list_buckets_listed(value: ListBucketsOutput, failure: Failure | None = None) -> Case[ListBucketsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_buckets_listed, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_buckets_provider_rejected(value: ListBucketsOutput, failure: Failure | None = None) -> Case[ListBucketsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_buckets_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_buckets_invalid_response(value: ListBucketsOutput, failure: Failure | None = None) -> Case[ListBucketsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_buckets_invalid_response, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_buckets_defect(value: ListBucketsOutput, failure: Failure | None = None) -> Case[ListBucketsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_buckets_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_buckets_retry(failure: Failure, after_seconds: float = 0) -> Case[ListBucketsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_buckets_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_buckets_owned_buckets() -> Case[ListBucketsOutput]:
    return Case.paged(LISTED, (ListBucketsOutput(buckets=(BucketSummary(name='acme-reports', creation_date=datetime.fromisoformat("2026-10-25T09:00:00Z".replace('Z', '+00:00')), region='eu-west-1'),), next_continuation_token='bucket-page-2'), ListBucketsOutput(buckets=(BucketSummary(name='acme-archive', creation_date=datetime.fromisoformat("2026-10-24T09:00:00Z".replace('Z', '+00:00')), region='eu-west-1'),), next_continuation_token='bucket-page-3'), ListBucketsOutput(buckets=(BucketSummary(name='acme-backups', creation_date=datetime.fromisoformat("2026-10-23T09:00:00Z".replace('Z', '+00:00')), region='eu-west-1'),))))

setattr(list_buckets_owned_buckets, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_bucket_created(value: CreatedBucket, failure: Failure | None = None) -> Case[CreatedBucket]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_bucket_created, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_bucket_provider_rejected(value: CreatedBucket, failure: Failure | None = None) -> Case[CreatedBucket]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_bucket_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_bucket_defect(value: CreatedBucket, failure: Failure | None = None) -> Case[CreatedBucket]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_bucket_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_bucket_uncertain(value: CreatedBucket, failure: Failure) -> Case[CreatedBucket]:
    return Case.uncertain(value, failure)

setattr(create_bucket_uncertain, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_bucket_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedBucket]:
    return Case.retry(failure, after_seconds)

setattr(create_bucket_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_bucket_created_bucket() -> Case[CreatedBucket]:
    return Case.branch_result(CREATED, CreatedBucket(bucket='acme-reports', region='eu-west-1'))

setattr(create_bucket_created_bucket, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_bucket_deleted(value: DeletedBucket, failure: Failure | None = None) -> Case[DeletedBucket]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_bucket_deleted, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_bucket_provider_rejected(value: DeletedBucket, failure: Failure | None = None) -> Case[DeletedBucket]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_bucket_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_bucket_defect(value: DeletedBucket, failure: Failure | None = None) -> Case[DeletedBucket]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_bucket_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_bucket_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedBucket]:
    return Case.retry(failure, after_seconds)

setattr(delete_bucket_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_bucket_deleted_bucket() -> Case[DeletedBucket]:
    return Case.branch_result(DELETED, DeletedBucket(bucket='acme-reports'))

setattr(delete_bucket_deleted_bucket, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_folder_created(value: CreatedFolder, failure: Failure | None = None) -> Case[CreatedFolder]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_folder_created, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_folder_provider_rejected(value: CreatedFolder, failure: Failure | None = None) -> Case[CreatedFolder]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_folder_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_folder_defect(value: CreatedFolder, failure: Failure | None = None) -> Case[CreatedFolder]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_folder_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedFolder]:
    return Case.retry(failure, after_seconds)

setattr(create_folder_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def create_folder_created_folder() -> Case[CreatedFolder]:
    return Case.branch_result(CREATED, CreatedFolder(bucket='acme-reports', prefix='reports/2026/'))

setattr(create_folder_created_folder, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_folder_deleted(value: DeletedFolder, failure: Failure | None = None) -> Case[DeletedFolder]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_folder_deleted, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_folder_provider_rejected(value: DeletedFolder, failure: Failure | None = None) -> Case[DeletedFolder]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_folder_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_folder_invalid_response(value: DeletedFolder, failure: Failure | None = None) -> Case[DeletedFolder]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_folder_invalid_response, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_folder_defect(value: DeletedFolder, failure: Failure | None = None) -> Case[DeletedFolder]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_folder_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedFolder]:
    return Case.retry(failure, after_seconds)

setattr(delete_folder_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_folder_deleted_folder() -> Case[DeletedFolder]:
    return Case.branch_result(DELETED, DeletedFolder(bucket='acme-reports', prefix='reports/2026/'))

setattr(delete_folder_deleted_folder, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_folders_listed(value: ListFoldersOutput, failure: Failure | None = None) -> Case[ListFoldersOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_folders_listed, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_folders_not_found(value: ListFoldersOutput, failure: Failure | None = None) -> Case[ListFoldersOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_folders_not_found, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_folders_provider_rejected(value: ListFoldersOutput, failure: Failure | None = None) -> Case[ListFoldersOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_folders_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_folders_invalid_response(value: ListFoldersOutput, failure: Failure | None = None) -> Case[ListFoldersOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_folders_invalid_response, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_folders_defect(value: ListFoldersOutput, failure: Failure | None = None) -> Case[ListFoldersOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_folders_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_folders_retry(failure: Failure, after_seconds: float = 0) -> Case[ListFoldersOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_folders_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_folders_child_folders() -> Case[ListFoldersOutput]:
    return Case.paged(LISTED, (ListFoldersOutput(bucket='acme-reports', parent_prefix='reports/', folders=('reports/2024/',), next_continuation_token='folders-page-2', is_truncated=True), ListFoldersOutput(bucket='acme-reports', parent_prefix='reports/', folders=('reports/2025/',), next_continuation_token='folders-page-3', is_truncated=True), ListFoldersOutput(bucket='acme-reports', parent_prefix='reports/', folders=('reports/2026/',), is_truncated=False)))

setattr(list_folders_child_folders, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_found(value: ListObjectsOutput, failure: Failure | None = None) -> Case[ListObjectsOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(list_objects_found, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_not_found(value: ListObjectsOutput, failure: Failure | None = None) -> Case[ListObjectsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_objects_not_found, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_provider_rejected(value: ListObjectsOutput, failure: Failure | None = None) -> Case[ListObjectsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_objects_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_invalid_response(value: ListObjectsOutput, failure: Failure | None = None) -> Case[ListObjectsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_objects_invalid_response, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_defect(value: ListObjectsOutput, failure: Failure | None = None) -> Case[ListObjectsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_objects_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_retry(failure: Failure, after_seconds: float = 0) -> Case[ListObjectsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_objects_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_archived_reports() -> Case[ListObjectsOutput]:
    return Case.paged(FOUND, (ListObjectsOutput(bucket='acme-reports', prefix='reports/', objects=(ObjectSummary(key='reports/ops-weekly.md', size_bytes=72, e_tag='"eccaf41434e0ed82b7154a7fd586cc58"', last_modified=datetime.fromisoformat("2026-10-25T09:00:00Z".replace('Z', '+00:00'))),), is_truncated=True, next_continuation_token='page-2'), ListObjectsOutput(bucket='acme-reports', prefix='reports/', objects=(ObjectSummary(key='reports/q1.md', size_bytes=31, last_modified=datetime.fromisoformat("2026-09-01T09:00:00Z".replace('Z', '+00:00'))),), is_truncated=True, next_continuation_token='page-3'), ListObjectsOutput(bucket='acme-reports', prefix='reports/', objects=(ObjectSummary(key='reports/team.md', size_bytes=48, last_modified=datetime.fromisoformat("2026-08-01T09:00:00Z".replace('Z', '+00:00'))),), is_truncated=False)))

setattr(list_objects_archived_reports, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_no_reports() -> Case[ListObjectsOutput]:
    return Case.branch_result(NOT_FOUND, ListObjectsOutput(bucket='acme-reports', prefix='reports/missing/', is_truncated=False), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listObjects", "No objects matched the prefix."))

setattr(list_objects_no_reports, '__module__', "dex_connectors.amazon_s3.s3mock")

def list_objects_list_denied() -> Case[ListObjectsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, ListObjectsOutput(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listObjects", "S3 denied the bucket listing."))

setattr(list_objects_list_denied, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_found(value: ObjectMetadata, failure: Failure | None = None) -> Case[ObjectMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(head_object_found, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_not_found(value: ObjectMetadata, failure: Failure | None = None) -> Case[ObjectMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(head_object_not_found, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_provider_rejected(value: ObjectMetadata, failure: Failure | None = None) -> Case[ObjectMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(head_object_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_invalid_response(value: ObjectMetadata, failure: Failure | None = None) -> Case[ObjectMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(head_object_invalid_response, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_defect(value: ObjectMetadata, failure: Failure | None = None) -> Case[ObjectMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(head_object_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_retry(failure: Failure, after_seconds: float = 0) -> Case[ObjectMetadata]:
    return Case.retry(failure, after_seconds)

setattr(head_object_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_archived_report_metadata() -> Case[ObjectMetadata]:
    return Case.branch_result(FOUND, ObjectMetadata(bucket='acme-reports', key='reports/ops-weekly.md', size_bytes=72, e_tag='"eccaf41434e0ed82b7154a7fd586cc58"', content_type='text/markdown; charset=utf-8', last_modified=datetime.fromisoformat("2026-10-25T09:00:00Z".replace('Z', '+00:00')), metadata={'report-id': 'ops-weekly', 'generator': 'dex-s3-report-archive', 'dex-idempotency-key': '8a62f575-7f36-5370-af29-4aadf17e894c'}))

setattr(head_object_archived_report_metadata, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_missing_report_metadata() -> Case[ObjectMetadata]:
    return Case.branch_result(NOT_FOUND, ObjectMetadata(bucket='acme-reports', key='reports/missing.md'), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "headObject", "The object was not found."))

setattr(head_object_missing_report_metadata, '__module__', "dex_connectors.amazon_s3.s3mock")

def head_object_metadata_denied() -> Case[ObjectMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, ObjectMetadata(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "headObject", "S3 denied the metadata read."))

setattr(head_object_metadata_denied, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_read(value: ObjectText, failure: Failure | None = None) -> Case[ObjectText]:
    return Case.branch_result(READ, value, failure)

setattr(get_object_text_read, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_not_found(value: ObjectText, failure: Failure | None = None) -> Case[ObjectText]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_object_text_not_found, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_unsupported_content(value: ObjectText, failure: Failure | None = None) -> Case[ObjectText]:
    return Case.branch_result(UNSUPPORTED_CONTENT, value, failure)

setattr(get_object_text_unsupported_content, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_too_large(value: ObjectText, failure: Failure | None = None) -> Case[ObjectText]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(get_object_text_too_large, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_provider_rejected(value: ObjectText, failure: Failure | None = None) -> Case[ObjectText]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_object_text_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_invalid_response(value: ObjectText, failure: Failure | None = None) -> Case[ObjectText]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_object_text_invalid_response, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_defect(value: ObjectText, failure: Failure | None = None) -> Case[ObjectText]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_object_text_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_retry(failure: Failure, after_seconds: float = 0) -> Case[ObjectText]:
    return Case.retry(failure, after_seconds)

setattr(get_object_text_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_archived_report_text() -> Case[ObjectText]:
    return Case.branch_result(READ, ObjectText(bucket='acme-reports', key='reports/ops-weekly.md', content_type='text/markdown; charset=utf-8', e_tag='"eccaf41434e0ed82b7154a7fd586cc58"', last_modified=datetime.fromisoformat("2026-10-25T09:00:00Z".replace('Z', '+00:00')), size_bytes=72, text='# Ops weekly\n\nReport ID: ops-weekly\n\n- Refunds above 500 need approval.\n'))

setattr(get_object_text_archived_report_text, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_missing_report_text() -> Case[ObjectText]:
    return Case.branch_result(NOT_FOUND, ObjectText(bucket='acme-reports', key='reports/missing.md'), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "getObjectText", "The object was not found."))

setattr(get_object_text_missing_report_text, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_binary_report() -> Case[ObjectText]:
    return Case.branch_result(UNSUPPORTED_CONTENT, ObjectText(bucket='acme-reports', key='reports/diagram.pdf', content_type='application/pdf', size_bytes=2048), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "getObjectText", "The object is not UTF-8 text."))

setattr(get_object_text_binary_report, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_oversized_report() -> Case[ObjectText]:
    return Case.branch_result(TOO_LARGE, ObjectText(bucket='acme-reports', key='reports/archive-large.md', content_type='text/markdown', size_bytes=5242880), Failure(FailureKind.RESPONSE_TOO_LARGE, CONNECTOR_ID, "getObjectText", "The object exceeds maxTextBytes."))

setattr(get_object_text_oversized_report, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_text_text_read_denied() -> Case[ObjectText]:
    return Case.branch_result(PROVIDER_REJECTED, ObjectText(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "getObjectText", "S3 denied the object read."))

setattr(get_object_text_text_read_denied, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_read(value: ObjectBytes, failure: Failure | None = None) -> Case[ObjectBytes]:
    return Case.branch_result(READ, value, failure)

setattr(get_object_bytes_read, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_not_found(value: ObjectBytes, failure: Failure | None = None) -> Case[ObjectBytes]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_object_bytes_not_found, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_too_large(value: ObjectBytes, failure: Failure | None = None) -> Case[ObjectBytes]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(get_object_bytes_too_large, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_invalid_response(value: ObjectBytes, failure: Failure | None = None) -> Case[ObjectBytes]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_object_bytes_invalid_response, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_provider_rejected(value: ObjectBytes, failure: Failure | None = None) -> Case[ObjectBytes]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_object_bytes_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_defect(value: ObjectBytes, failure: Failure | None = None) -> Case[ObjectBytes]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_object_bytes_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_retry(failure: Failure, after_seconds: float = 0) -> Case[ObjectBytes]:
    return Case.retry(failure, after_seconds)

setattr(get_object_bytes_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_report_bytes() -> Case[ObjectBytes]:
    return Case.branch_result(READ, ObjectBytes(bucket='acme-reports', key='reports/ops-weekly.md', content_type='text/markdown', size_bytes=6, bytes='d2Vla2x5'))

setattr(get_object_bytes_report_bytes, '__module__', "dex_connectors.amazon_s3.s3mock")

def get_object_bytes_bytes_too_large() -> Case[ObjectBytes]:
    return Case.branch_result(TOO_LARGE, ObjectBytes(bucket='acme-reports', key='reports/large.bin', size_bytes=10485760), Failure(FailureKind.RESPONSE_TOO_LARGE, CONNECTOR_ID, "getObjectBytes", "The object exceeds maxResponseBytes."))

setattr(get_object_bytes_bytes_too_large, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_stored(value: StoredObject, failure: Failure | None = None) -> Case[StoredObject]:
    return Case.branch_result(STORED, value, failure)

setattr(put_object_stored, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_already_exists(value: StoredObject, failure: Failure | None = None) -> Case[StoredObject]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(put_object_already_exists, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_provider_rejected(value: StoredObject, failure: Failure | None = None) -> Case[StoredObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(put_object_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_defect(value: StoredObject, failure: Failure | None = None) -> Case[StoredObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(put_object_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_retry(failure: Failure, after_seconds: float = 0) -> Case[StoredObject]:
    return Case.retry(failure, after_seconds)

setattr(put_object_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_stored_ops_report() -> Case[StoredObject]:
    return Case.branch_result(STORED, StoredObject(bucket='acme-reports', key='reports/ops-weekly.md', e_tag='"eccaf41434e0ed82b7154a7fd586cc58"', size_bytes=72, content_type='text/markdown; charset=utf-8'))

setattr(put_object_stored_ops_report, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_report_already_exists() -> Case[StoredObject]:
    return Case.branch_result(ALREADY_EXISTS, StoredObject(bucket='acme-reports', key='reports/ops-weekly.md', e_tag='"existing-report"', size_bytes=43, content_type='text/markdown; charset=utf-8', last_modified=datetime.fromisoformat("2026-10-24T09:00:00Z".replace('Z', '+00:00'))), Failure(FailureKind.CONFLICT, CONNECTOR_ID, "putObject", "Another object already occupies the key."))

setattr(put_object_report_already_exists, '__module__', "dex_connectors.amazon_s3.s3mock")

def put_object_store_denied() -> Case[StoredObject]:
    return Case.branch_result(PROVIDER_REJECTED, StoredObject(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "putObject", "S3 denied the object write."))

setattr(put_object_store_denied, '__module__', "dex_connectors.amazon_s3.s3mock")

def copy_object_copied(value: CopiedObject, failure: Failure | None = None) -> Case[CopiedObject]:
    return Case.branch_result(COPIED, value, failure)

setattr(copy_object_copied, '__module__', "dex_connectors.amazon_s3.s3mock")

def copy_object_provider_rejected(value: CopiedObject, failure: Failure | None = None) -> Case[CopiedObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(copy_object_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def copy_object_defect(value: CopiedObject, failure: Failure | None = None) -> Case[CopiedObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(copy_object_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def copy_object_uncertain(value: CopiedObject, failure: Failure) -> Case[CopiedObject]:
    return Case.uncertain(value, failure)

setattr(copy_object_uncertain, '__module__', "dex_connectors.amazon_s3.s3mock")

def copy_object_retry(failure: Failure, after_seconds: float = 0) -> Case[CopiedObject]:
    return Case.retry(failure, after_seconds)

setattr(copy_object_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def copy_object_copied_report() -> Case[CopiedObject]:
    return Case.branch_result(COPIED, CopiedObject(source_bucket='acme-reports', source_key='reports/ops-weekly.md', destination_bucket='acme-archive', destination_key='reports/ops-weekly.md', e_tag='"copied-report"'))

setattr(copy_object_copied_report, '__module__', "dex_connectors.amazon_s3.s3mock")

def copy_object_copy_denied() -> Case[CopiedObject]:
    return Case.branch_result(PROVIDER_REJECTED, CopiedObject(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "copyObject", "S3 denied the object copy."))

setattr(copy_object_copy_denied, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_object_deleted(value: DeletedObject, failure: Failure | None = None) -> Case[DeletedObject]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_object_deleted, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_object_provider_rejected(value: DeletedObject, failure: Failure | None = None) -> Case[DeletedObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_object_provider_rejected, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_object_defect(value: DeletedObject, failure: Failure | None = None) -> Case[DeletedObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_object_defect, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_object_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedObject]:
    return Case.retry(failure, after_seconds)

setattr(delete_object_retry, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_object_deleted_report() -> Case[DeletedObject]:
    return Case.branch_result(DELETED, DeletedObject(bucket='acme-reports', key='reports/ops-weekly.md'))

setattr(delete_object_deleted_report, '__module__', "dex_connectors.amazon_s3.s3mock")

def delete_object_delete_denied() -> Case[DeletedObject]:
    return Case.branch_result(PROVIDER_REJECTED, DeletedObject(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "deleteObject", "S3 denied the object deletion."))

setattr(delete_object_delete_denied, '__module__', "dex_connectors.amazon_s3.s3mock")


class Mock:

    def __init__(self, connection_name: str = "amazon-s3") -> None:
        self.list_buckets_script: Query[ListBucketsInput, ListBucketsOutput] = Query(LIST_BUCKETS_DEFINITION)
        self.list_buckets_script.default(list_buckets_owned_buckets())
        self.create_bucket_script: Mutation[CreateBucketInput, CreatedBucket] = Mutation(CREATE_BUCKET_DEFINITION)
        self.create_bucket_script.default(create_bucket_created_bucket())
        self.delete_bucket_script: Mutation[DeleteBucketInput, DeletedBucket] = Mutation(DELETE_BUCKET_DEFINITION)
        self.delete_bucket_script.default(delete_bucket_deleted_bucket())
        self.create_folder_script: Mutation[CreateFolderInput, CreatedFolder] = Mutation(CREATE_FOLDER_DEFINITION)
        self.create_folder_script.default(create_folder_created_folder())
        self.delete_folder_script: Mutation[DeleteFolderInput, DeletedFolder] = Mutation(DELETE_FOLDER_DEFINITION)
        self.delete_folder_script.default(delete_folder_deleted_folder())
        self.list_folders_script: Query[ListFoldersInput, ListFoldersOutput] = Query(LIST_FOLDERS_DEFINITION)
        self.list_folders_script.default(list_folders_child_folders())
        self.list_objects_script: Query[ListObjectsInput, ListObjectsOutput] = Query(LIST_OBJECTS_DEFINITION)
        self.list_objects_script.default(list_objects_archived_reports())
        self.head_object_script: Query[HeadObjectInput, ObjectMetadata] = Query(HEAD_OBJECT_DEFINITION)
        self.head_object_script.default(head_object_archived_report_metadata())
        self.get_object_text_script: Query[GetObjectTextInput, ObjectText] = Query(GET_OBJECT_TEXT_DEFINITION)
        self.get_object_text_script.default(get_object_text_archived_report_text())
        self.get_object_bytes_script: Query[GetObjectBytesInput, ObjectBytes] = Query(GET_OBJECT_BYTES_DEFINITION)
        self.get_object_bytes_script.default(get_object_bytes_report_bytes())
        self.put_object_script: Mutation[PutObjectInput, StoredObject] = Mutation(PUT_OBJECT_DEFINITION)
        self.put_object_script.default(put_object_stored_ops_report())
        self.copy_object_script: Mutation[CopyObjectInput, CopiedObject] = Mutation(COPY_OBJECT_DEFINITION)
        self.copy_object_script.default(copy_object_copied_report())
        self.delete_object_script: Mutation[DeleteObjectInput, DeletedObject] = Mutation(DELETE_OBJECT_DEFINITION)
        self.delete_object_script.default(delete_object_deleted_report())
        self._connection = new_connection_with_operations(
            list_buckets=self.list_buckets_script,
            create_bucket=self.create_bucket_script,
            delete_bucket=self.delete_bucket_script,
            create_folder=self.create_folder_script,
            delete_folder=self.delete_folder_script,
            list_folders=self.list_folders_script,
            list_objects=self.list_objects_script,
            head_object=self.head_object_script,
            get_object_text=self.get_object_text_script,
            get_object_bytes=self.get_object_bytes_script,
            put_object=self.put_object_script,
            copy_object=self.copy_object_script,
            delete_object=self.delete_object_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amazon_s3.s3mock")

__all__ = [
    "Mock",
    "list_buckets_listed",
    "list_buckets_provider_rejected",
    "list_buckets_invalid_response",
    "list_buckets_defect",
    "list_buckets_retry",
    "list_buckets_owned_buckets",
    "create_bucket_created",
    "create_bucket_provider_rejected",
    "create_bucket_defect",
    "create_bucket_uncertain",
    "create_bucket_retry",
    "create_bucket_created_bucket",
    "delete_bucket_deleted",
    "delete_bucket_provider_rejected",
    "delete_bucket_defect",
    "delete_bucket_retry",
    "delete_bucket_deleted_bucket",
    "create_folder_created",
    "create_folder_provider_rejected",
    "create_folder_defect",
    "create_folder_retry",
    "create_folder_created_folder",
    "delete_folder_deleted",
    "delete_folder_provider_rejected",
    "delete_folder_invalid_response",
    "delete_folder_defect",
    "delete_folder_retry",
    "delete_folder_deleted_folder",
    "list_folders_listed",
    "list_folders_not_found",
    "list_folders_provider_rejected",
    "list_folders_invalid_response",
    "list_folders_defect",
    "list_folders_retry",
    "list_folders_child_folders",
    "list_objects_found",
    "list_objects_not_found",
    "list_objects_provider_rejected",
    "list_objects_invalid_response",
    "list_objects_defect",
    "list_objects_retry",
    "list_objects_archived_reports",
    "list_objects_no_reports",
    "list_objects_list_denied",
    "head_object_found",
    "head_object_not_found",
    "head_object_provider_rejected",
    "head_object_invalid_response",
    "head_object_defect",
    "head_object_retry",
    "head_object_archived_report_metadata",
    "head_object_missing_report_metadata",
    "head_object_metadata_denied",
    "get_object_text_read",
    "get_object_text_not_found",
    "get_object_text_unsupported_content",
    "get_object_text_too_large",
    "get_object_text_provider_rejected",
    "get_object_text_invalid_response",
    "get_object_text_defect",
    "get_object_text_retry",
    "get_object_text_archived_report_text",
    "get_object_text_missing_report_text",
    "get_object_text_binary_report",
    "get_object_text_oversized_report",
    "get_object_text_text_read_denied",
    "get_object_bytes_read",
    "get_object_bytes_not_found",
    "get_object_bytes_too_large",
    "get_object_bytes_invalid_response",
    "get_object_bytes_provider_rejected",
    "get_object_bytes_defect",
    "get_object_bytes_retry",
    "get_object_bytes_report_bytes",
    "get_object_bytes_bytes_too_large",
    "put_object_stored",
    "put_object_already_exists",
    "put_object_provider_rejected",
    "put_object_defect",
    "put_object_retry",
    "put_object_stored_ops_report",
    "put_object_report_already_exists",
    "put_object_store_denied",
    "copy_object_copied",
    "copy_object_provider_rejected",
    "copy_object_defect",
    "copy_object_uncertain",
    "copy_object_retry",
    "copy_object_copied_report",
    "copy_object_copy_denied",
    "delete_object_deleted",
    "delete_object_provider_rejected",
    "delete_object_defect",
    "delete_object_retry",
    "delete_object_deleted_report",
    "delete_object_delete_denied",
]
