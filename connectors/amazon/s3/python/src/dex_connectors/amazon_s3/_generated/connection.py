# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, COPY_OBJECT_DEFINITION, CREATE_BUCKET_DEFINITION, CREATE_FOLDER_DEFINITION, DELETE_BUCKET_DEFINITION, DELETE_FOLDER_DEFINITION, DELETE_OBJECT_DEFINITION, GET_OBJECT_BYTES_DEFINITION, GET_OBJECT_TEXT_DEFINITION, HEAD_OBJECT_DEFINITION, LIST_BUCKETS_DEFINITION, LIST_FOLDERS_DEFINITION, LIST_OBJECTS_DEFINITION, PUT_OBJECT_DEFINITION
from ..models import CopiedObject, CopyObjectInput, CreateBucketInput, CreateFolderInput, CreatedBucket, CreatedFolder, DeleteBucketInput, DeleteFolderInput, DeleteObjectInput, DeletedBucket, DeletedFolder, DeletedObject, GetObjectBytesInput, GetObjectTextInput, HeadObjectInput, ListBucketsInput, ListBucketsOutput, ListFoldersInput, ListFoldersOutput, ListObjectsInput, ListObjectsOutput, ObjectBytes, ObjectMetadata, ObjectText, PutObjectInput, StoredObject

class Connection:

    __slots__ = ('_list_buckets', '_create_bucket', '_delete_bucket', '_create_folder', '_delete_folder', '_list_folders', '_list_objects', '_head_object', '_get_object_text', '_get_object_bytes', '_put_object', '_copy_object', '_delete_object', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_buckets: Query[ListBucketsInput, ListBucketsOutput],
        create_bucket: Mutation[CreateBucketInput, CreatedBucket],
        delete_bucket: Mutation[DeleteBucketInput, DeletedBucket],
        create_folder: Mutation[CreateFolderInput, CreatedFolder],
        delete_folder: Mutation[DeleteFolderInput, DeletedFolder],
        list_folders: Query[ListFoldersInput, ListFoldersOutput],
        list_objects: Query[ListObjectsInput, ListObjectsOutput],
        head_object: Query[HeadObjectInput, ObjectMetadata],
        get_object_text: Query[GetObjectTextInput, ObjectText],
        get_object_bytes: Query[GetObjectBytesInput, ObjectBytes],
        put_object: Mutation[PutObjectInput, StoredObject],
        copy_object: Mutation[CopyObjectInput, CopiedObject],
        delete_object: Mutation[DeleteObjectInput, DeletedObject],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_buckets is None or create_bucket is None or delete_bucket is None or create_folder is None or delete_folder is None or list_folders is None or list_objects is None or head_object is None or get_object_text is None or get_object_bytes is None or put_object is None or copy_object is None or delete_object is None:
            raise ValueError("Amazon S3 connection provider and operations are required")
        if list_buckets.definition().operation != LIST_BUCKETS_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if create_bucket.definition().operation != CREATE_BUCKET_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if delete_bucket.definition().operation != DELETE_BUCKET_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if create_folder.definition().operation != CREATE_FOLDER_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if delete_folder.definition().operation != DELETE_FOLDER_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if list_folders.definition().operation != LIST_FOLDERS_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if list_objects.definition().operation != LIST_OBJECTS_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if head_object.definition().operation != HEAD_OBJECT_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if get_object_text.definition().operation != GET_OBJECT_TEXT_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if get_object_bytes.definition().operation != GET_OBJECT_BYTES_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if put_object.definition().operation != PUT_OBJECT_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if copy_object.definition().operation != COPY_OBJECT_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        if delete_object.definition().operation != DELETE_OBJECT_DEFINITION.operation:
            raise ValueError("Amazon S3 connection operation identity differs")
        self.reference = reference
        self._list_buckets = list_buckets
        self._create_bucket = create_bucket
        self._delete_bucket = delete_bucket
        self._create_folder = create_folder
        self._delete_folder = delete_folder
        self._list_folders = list_folders
        self._list_objects = list_objects
        self._head_object = head_object
        self._get_object_text = get_object_text
        self._get_object_bytes = get_object_bytes
        self._put_object = put_object
        self._copy_object = copy_object
        self._delete_object = delete_object
        self._client = client

    def list_buckets(self) -> Query[ListBucketsInput, ListBucketsOutput]:
        return self._list_buckets

    def create_bucket(self) -> Mutation[CreateBucketInput, CreatedBucket]:
        return self._create_bucket

    def delete_bucket(self) -> Mutation[DeleteBucketInput, DeletedBucket]:
        return self._delete_bucket

    def create_folder(self) -> Mutation[CreateFolderInput, CreatedFolder]:
        return self._create_folder

    def delete_folder(self) -> Mutation[DeleteFolderInput, DeletedFolder]:
        return self._delete_folder

    def list_folders(self) -> Query[ListFoldersInput, ListFoldersOutput]:
        return self._list_folders

    def list_objects(self) -> Query[ListObjectsInput, ListObjectsOutput]:
        return self._list_objects

    def head_object(self) -> Query[HeadObjectInput, ObjectMetadata]:
        return self._head_object

    def get_object_text(self) -> Query[GetObjectTextInput, ObjectText]:
        return self._get_object_text

    def get_object_bytes(self) -> Query[GetObjectBytesInput, ObjectBytes]:
        return self._get_object_bytes

    def put_object(self) -> Mutation[PutObjectInput, StoredObject]:
        return self._put_object

    def copy_object(self) -> Mutation[CopyObjectInput, CopiedObject]:
        return self._copy_object

    def delete_object(self) -> Mutation[DeleteObjectInput, DeletedObject]:
        return self._delete_object

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "amazon_s3.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Amazon S3 connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.amazon_s3.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Amazon S3 client is required")
    return Connection(reference, client.list_buckets(), client.create_bucket(), client.delete_bucket(), client.create_folder(), client.delete_folder(), client.list_folders(), client.list_objects(), client.head_object(), client.get_object_text(), client.get_object_bytes(), client.put_object(), client.copy_object(), client.delete_object(), client)

setattr(new_connection, '__module__', 'dex_connectors.amazon_s3.connection')


def new_connection_with_operations(
    list_buckets: Query[ListBucketsInput, ListBucketsOutput],
    create_bucket: Mutation[CreateBucketInput, CreatedBucket],
    delete_bucket: Mutation[DeleteBucketInput, DeletedBucket],
    create_folder: Mutation[CreateFolderInput, CreatedFolder],
    delete_folder: Mutation[DeleteFolderInput, DeletedFolder],
    list_folders: Query[ListFoldersInput, ListFoldersOutput],
    list_objects: Query[ListObjectsInput, ListObjectsOutput],
    head_object: Query[HeadObjectInput, ObjectMetadata],
    get_object_text: Query[GetObjectTextInput, ObjectText],
    get_object_bytes: Query[GetObjectBytesInput, ObjectBytes],
    put_object: Mutation[PutObjectInput, StoredObject],
    copy_object: Mutation[CopyObjectInput, CopiedObject],
    delete_object: Mutation[DeleteObjectInput, DeletedObject],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_buckets, create_bucket, delete_bucket, create_folder, delete_folder, list_folders, list_objects, head_object, get_object_text, get_object_bytes, put_object, copy_object, delete_object)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.amazon_s3.connection')


class CredentialMaterialError(ValueError):
    "Stored Amazon S3 credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Amazon S3 stored credential does not match the connector credential fields")
        if set(material) - set(('access_key_id', 'secret_access_key', 'session_token')):
            raise CredentialMaterialError("Amazon S3 stored credential does not match the connector credential fields")
        access_key_id = material.get("access_key_id")
        if access_key_id is not None and not (isinstance(access_key_id, str)):
            raise CredentialMaterialError("Amazon S3 credential access_key_id has an invalid type")
        secret_access_key = material.get("secret_access_key")
        if secret_access_key is not None and not (isinstance(secret_access_key, str)):
            raise CredentialMaterialError("Amazon S3 credential secret_access_key has an invalid type")
        session_token = material.get("session_token")
        if session_token is not None and not (isinstance(session_token, str)):
            raise CredentialMaterialError("Amazon S3 credential session_token has an invalid type")
        if not access_key_id:
            raise CredentialMaterialError("Amazon S3 credential access_key_id is required")
        if not secret_access_key:
            raise CredentialMaterialError("Amazon S3 credential secret_access_key is required")
        return Credentials(SecretString(access_key_id), SecretString(secret_access_key), SecretString(session_token or ''))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Amazon S3 connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Amazon S3 project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Amazon S3 project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.amazon_s3.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"region", "endpoint", "addressingStyle", "defaultBucket", "listPageSize", "maxResponseBytes", "maxTextBytes", "maxUploadBytes"}:
        raise ValueError("Amazon S3 configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "region" in value and value["region"] != '':
        region = value["region"]
        if not (isinstance(region, str)):
            raise ValueError("Amazon S3 configuration region has an invalid type")
        config_arguments['region'] = region
    if "endpoint" in value and value["endpoint"] != '':
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Amazon S3 configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    else:
        config_arguments['endpoint'] = ''
    if "addressingStyle" in value and value["addressingStyle"] != '':
        addressing_style = value["addressingStyle"]
        if not (isinstance(addressing_style, str) and addressing_style in ('auto', 'virtualHosted', 'path')):
            raise ValueError("Amazon S3 configuration addressingStyle has an invalid type")
        config_arguments['addressing_style'] = addressing_style
    if "defaultBucket" in value and value["defaultBucket"] != '':
        default_bucket = value["defaultBucket"]
        if not (isinstance(default_bucket, str)):
            raise ValueError("Amazon S3 configuration defaultBucket has an invalid type")
        config_arguments['default_bucket'] = default_bucket
    else:
        config_arguments['default_bucket'] = ''
    if "listPageSize" in value and value["listPageSize"] != '':
        list_page_size = value["listPageSize"]
        if not (type(list_page_size) is int):
            raise ValueError("Amazon S3 configuration listPageSize has an invalid type")
        config_arguments['list_page_size'] = list_page_size
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Amazon S3 configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "maxTextBytes" in value and value["maxTextBytes"] != '':
        max_text_bytes = value["maxTextBytes"]
        if not (type(max_text_bytes) is int):
            raise ValueError("Amazon S3 configuration maxTextBytes has an invalid type")
        config_arguments['max_text_bytes'] = max_text_bytes
    if "maxUploadBytes" in value and value["maxUploadBytes"] != '':
        max_upload_bytes = value["maxUploadBytes"]
        if not (type(max_upload_bytes) is int):
            raise ValueError("Amazon S3 configuration maxUploadBytes has an invalid type")
        config_arguments['max_upload_bytes'] = max_upload_bytes
    return Config(**config_arguments)
