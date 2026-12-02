# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import BlobDeleteResult, BlobDownload, BlobWriteResult, BlobsPage, ContainerDeleteResult, ContainerProperties, ContainerWriteResult, ContainersPage, CreateContainerInput, DeleteBlobInput, DeleteContainerInput, GetBlobInput, GetContainerInput, ListBlobsInput, ListContainersInput, PutBlobInput
from .definitions import CONNECTOR_ID, ALREADY_EXISTS, CREATED, CREATE_CONTAINER_DEFINITION, DEFECT, DELETED, DELETE_BLOB_DEFINITION, DELETE_CONTAINER_DEFINITION, DOWNLOADED, FOUND, GET_BLOB_DEFINITION, GET_CONTAINER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_BLOBS_DEFINITION, LIST_CONTAINERS_DEFINITION, MISSING, PROVIDER_REJECTED, PUT_BLOB_DEFINITION, STORED

def list_containers_listed(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_containers_listed, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_containers_provider_rejected(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_containers_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_containers_invalid_response(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_containers_invalid_response, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_containers_defect(value: ContainersPage, failure: Failure | None = None) -> Case[ContainersPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_containers_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_containers_retry(failure: Failure, after_seconds: float = 0) -> Case[ContainersPage]:
    return Case.retry(failure, after_seconds)

setattr(list_containers_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_containers_listed_default() -> Case[ContainersPage]:
    return Case.branch_result(LISTED, ContainersPage(names=('docs',), next_marker=''))

setattr(list_containers_listed_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_container_found(value: ContainerProperties, failure: Failure | None = None) -> Case[ContainerProperties]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_container_found, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_container_missing(value: ContainerProperties, failure: Failure | None = None) -> Case[ContainerProperties]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_container_missing, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_container_provider_rejected(value: ContainerProperties, failure: Failure | None = None) -> Case[ContainerProperties]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_container_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_container_invalid_response(value: ContainerProperties, failure: Failure | None = None) -> Case[ContainerProperties]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_container_invalid_response, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_container_defect(value: ContainerProperties, failure: Failure | None = None) -> Case[ContainerProperties]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_container_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_container_retry(failure: Failure, after_seconds: float = 0) -> Case[ContainerProperties]:
    return Case.retry(failure, after_seconds)

setattr(get_container_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_container_found_default() -> Case[ContainerProperties]:
    return Case.branch_result(FOUND, ContainerProperties(etag='"0x1"', last_modified='Mon, 02 Jan 2006 15:04:05 GMT'))

setattr(get_container_found_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def create_container_created(value: ContainerWriteResult, failure: Failure | None = None) -> Case[ContainerWriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_container_created, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def create_container_already_exists(value: ContainerWriteResult, failure: Failure | None = None) -> Case[ContainerWriteResult]:
    return Case.branch_result(ALREADY_EXISTS, value, failure)

setattr(create_container_already_exists, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def create_container_provider_rejected(value: ContainerWriteResult, failure: Failure | None = None) -> Case[ContainerWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_container_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def create_container_invalid_response(value: ContainerWriteResult, failure: Failure | None = None) -> Case[ContainerWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_container_invalid_response, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def create_container_defect(value: ContainerWriteResult, failure: Failure | None = None) -> Case[ContainerWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_container_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def create_container_retry(failure: Failure, after_seconds: float = 0) -> Case[ContainerWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_container_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def create_container_created_default() -> Case[ContainerWriteResult]:
    return Case.branch_result(CREATED, ContainerWriteResult(container='docs'))

setattr(create_container_created_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_container_deleted(value: ContainerDeleteResult, failure: Failure | None = None) -> Case[ContainerDeleteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_container_deleted, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_container_provider_rejected(value: ContainerDeleteResult, failure: Failure | None = None) -> Case[ContainerDeleteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_container_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_container_defect(value: ContainerDeleteResult, failure: Failure | None = None) -> Case[ContainerDeleteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_container_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_container_retry(failure: Failure, after_seconds: float = 0) -> Case[ContainerDeleteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_container_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_container_deleted_default() -> Case[ContainerDeleteResult]:
    return Case.branch_result(DELETED, ContainerDeleteResult(deleted=True))

setattr(delete_container_deleted_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_blobs_listed(value: BlobsPage, failure: Failure | None = None) -> Case[BlobsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_blobs_listed, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_blobs_missing(value: BlobsPage, failure: Failure | None = None) -> Case[BlobsPage]:
    return Case.branch_result(MISSING, value, failure)

setattr(list_blobs_missing, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_blobs_provider_rejected(value: BlobsPage, failure: Failure | None = None) -> Case[BlobsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_blobs_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_blobs_invalid_response(value: BlobsPage, failure: Failure | None = None) -> Case[BlobsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_blobs_invalid_response, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_blobs_defect(value: BlobsPage, failure: Failure | None = None) -> Case[BlobsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_blobs_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_blobs_retry(failure: Failure, after_seconds: float = 0) -> Case[BlobsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_blobs_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def list_blobs_listed_default() -> Case[BlobsPage]:
    return Case.branch_result(LISTED, BlobsPage(names=('example.txt',), next_marker=''))

setattr(list_blobs_listed_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def put_blob_stored(value: BlobWriteResult, failure: Failure | None = None) -> Case[BlobWriteResult]:
    return Case.branch_result(STORED, value, failure)

setattr(put_blob_stored, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def put_blob_provider_rejected(value: BlobWriteResult, failure: Failure | None = None) -> Case[BlobWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(put_blob_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def put_blob_invalid_response(value: BlobWriteResult, failure: Failure | None = None) -> Case[BlobWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(put_blob_invalid_response, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def put_blob_defect(value: BlobWriteResult, failure: Failure | None = None) -> Case[BlobWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(put_blob_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def put_blob_retry(failure: Failure, after_seconds: float = 0) -> Case[BlobWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(put_blob_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def put_blob_stored_default() -> Case[BlobWriteResult]:
    return Case.branch_result(STORED, BlobWriteResult(etag='"0x1"'))

setattr(put_blob_stored_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_blob_deleted(value: BlobDeleteResult, failure: Failure | None = None) -> Case[BlobDeleteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_blob_deleted, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_blob_provider_rejected(value: BlobDeleteResult, failure: Failure | None = None) -> Case[BlobDeleteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_blob_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_blob_defect(value: BlobDeleteResult, failure: Failure | None = None) -> Case[BlobDeleteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_blob_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_blob_retry(failure: Failure, after_seconds: float = 0) -> Case[BlobDeleteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_blob_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def delete_blob_deleted_default() -> Case[BlobDeleteResult]:
    return Case.branch_result(DELETED, BlobDeleteResult(deleted=True))

setattr(delete_blob_deleted_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_blob_downloaded(value: BlobDownload, failure: Failure | None = None) -> Case[BlobDownload]:
    return Case.branch_result(DOWNLOADED, value, failure)

setattr(get_blob_downloaded, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_blob_missing(value: BlobDownload, failure: Failure | None = None) -> Case[BlobDownload]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_blob_missing, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_blob_provider_rejected(value: BlobDownload, failure: Failure | None = None) -> Case[BlobDownload]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_blob_provider_rejected, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_blob_invalid_response(value: BlobDownload, failure: Failure | None = None) -> Case[BlobDownload]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_blob_invalid_response, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_blob_defect(value: BlobDownload, failure: Failure | None = None) -> Case[BlobDownload]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_blob_defect, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_blob_retry(failure: Failure, after_seconds: float = 0) -> Case[BlobDownload]:
    return Case.retry(failure, after_seconds)

setattr(get_blob_retry, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

def get_blob_downloaded_default() -> Case[BlobDownload]:
    return Case.branch_result(DOWNLOADED, BlobDownload(data_base64='aGVsbG8=', content_type='text/plain', etag='"0x1"'))

setattr(get_blob_downloaded_default, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")


class Mock:

    def __init__(self, connection_name: str = "microsoft-azure-blob") -> None:
        self.list_containers_script: Query[ListContainersInput, ContainersPage] = Query(LIST_CONTAINERS_DEFINITION)
        self.list_containers_script.default(list_containers_listed_default())
        self.get_container_script: Query[GetContainerInput, ContainerProperties] = Query(GET_CONTAINER_DEFINITION)
        self.get_container_script.default(get_container_found_default())
        self.create_container_script: Mutation[CreateContainerInput, ContainerWriteResult] = Mutation(CREATE_CONTAINER_DEFINITION)
        self.create_container_script.default(create_container_created_default())
        self.delete_container_script: Mutation[DeleteContainerInput, ContainerDeleteResult] = Mutation(DELETE_CONTAINER_DEFINITION)
        self.delete_container_script.default(delete_container_deleted_default())
        self.list_blobs_script: Query[ListBlobsInput, BlobsPage] = Query(LIST_BLOBS_DEFINITION)
        self.list_blobs_script.default(list_blobs_listed_default())
        self.put_blob_script: Mutation[PutBlobInput, BlobWriteResult] = Mutation(PUT_BLOB_DEFINITION)
        self.put_blob_script.default(put_blob_stored_default())
        self.delete_blob_script: Mutation[DeleteBlobInput, BlobDeleteResult] = Mutation(DELETE_BLOB_DEFINITION)
        self.delete_blob_script.default(delete_blob_deleted_default())
        self.get_blob_script: Query[GetBlobInput, BlobDownload] = Query(GET_BLOB_DEFINITION)
        self.get_blob_script.default(get_blob_downloaded_default())
        self._connection = new_connection_with_operations(
            list_containers=self.list_containers_script,
            get_container=self.get_container_script,
            create_container=self.create_container_script,
            delete_container=self.delete_container_script,
            list_blobs=self.list_blobs_script,
            put_blob=self.put_blob_script,
            delete_blob=self.delete_blob_script,
            get_blob=self.get_blob_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.microsoft_azure_blob.azureblobmock")

__all__ = [
    "Mock",
    "list_containers_listed",
    "list_containers_provider_rejected",
    "list_containers_invalid_response",
    "list_containers_defect",
    "list_containers_retry",
    "list_containers_listed_default",
    "get_container_found",
    "get_container_missing",
    "get_container_provider_rejected",
    "get_container_invalid_response",
    "get_container_defect",
    "get_container_retry",
    "get_container_found_default",
    "create_container_created",
    "create_container_already_exists",
    "create_container_provider_rejected",
    "create_container_invalid_response",
    "create_container_defect",
    "create_container_retry",
    "create_container_created_default",
    "delete_container_deleted",
    "delete_container_provider_rejected",
    "delete_container_defect",
    "delete_container_retry",
    "delete_container_deleted_default",
    "list_blobs_listed",
    "list_blobs_missing",
    "list_blobs_provider_rejected",
    "list_blobs_invalid_response",
    "list_blobs_defect",
    "list_blobs_retry",
    "list_blobs_listed_default",
    "put_blob_stored",
    "put_blob_provider_rejected",
    "put_blob_invalid_response",
    "put_blob_defect",
    "put_blob_retry",
    "put_blob_stored_default",
    "delete_blob_deleted",
    "delete_blob_provider_rejected",
    "delete_blob_defect",
    "delete_blob_retry",
    "delete_blob_deleted_default",
    "get_blob_downloaded",
    "get_blob_missing",
    "get_blob_provider_rejected",
    "get_blob_invalid_response",
    "get_blob_defect",
    "get_blob_retry",
    "get_blob_downloaded_default",
]
