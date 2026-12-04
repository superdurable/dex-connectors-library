# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CONTAINER_DEFINITION, DELETE_BLOB_DEFINITION, DELETE_CONTAINER_DEFINITION, GET_BLOB_DEFINITION, GET_CONTAINER_DEFINITION, LIST_BLOBS_DEFINITION, LIST_CONTAINERS_DEFINITION, PUT_BLOB_DEFINITION
from ..models import BlobDeleteResult, BlobDownload, BlobWriteResult, BlobsPage, ContainerDeleteResult, ContainerProperties, ContainerWriteResult, ContainersPage, CreateContainerInput, DeleteBlobInput, DeleteContainerInput, GetBlobInput, GetContainerInput, ListBlobsInput, ListContainersInput, PutBlobInput

class Connection:

    __slots__ = ('_list_containers', '_get_container', '_create_container', '_delete_container', '_list_blobs', '_put_blob', '_delete_blob', '_get_blob', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_containers: Query[ListContainersInput, ContainersPage],
        get_container: Query[GetContainerInput, ContainerProperties],
        create_container: Mutation[CreateContainerInput, ContainerWriteResult],
        delete_container: Mutation[DeleteContainerInput, ContainerDeleteResult],
        list_blobs: Query[ListBlobsInput, BlobsPage],
        put_blob: Mutation[PutBlobInput, BlobWriteResult],
        delete_blob: Mutation[DeleteBlobInput, BlobDeleteResult],
        get_blob: Query[GetBlobInput, BlobDownload],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_containers is None or get_container is None or create_container is None or delete_container is None or list_blobs is None or put_blob is None or delete_blob is None or get_blob is None:
            raise ValueError("Azure Blob Storage connection provider and operations are required")
        if list_containers.definition().operation != LIST_CONTAINERS_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        if get_container.definition().operation != GET_CONTAINER_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        if create_container.definition().operation != CREATE_CONTAINER_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        if delete_container.definition().operation != DELETE_CONTAINER_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        if list_blobs.definition().operation != LIST_BLOBS_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        if put_blob.definition().operation != PUT_BLOB_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        if delete_blob.definition().operation != DELETE_BLOB_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        if get_blob.definition().operation != GET_BLOB_DEFINITION.operation:
            raise ValueError("Azure Blob Storage connection operation identity differs")
        self.reference = reference
        self._list_containers = list_containers
        self._get_container = get_container
        self._create_container = create_container
        self._delete_container = delete_container
        self._list_blobs = list_blobs
        self._put_blob = put_blob
        self._delete_blob = delete_blob
        self._get_blob = get_blob
        self._client = client

    def list_containers(self) -> Query[ListContainersInput, ContainersPage]:
        return self._list_containers

    def get_container(self) -> Query[GetContainerInput, ContainerProperties]:
        return self._get_container

    def create_container(self) -> Mutation[CreateContainerInput, ContainerWriteResult]:
        return self._create_container

    def delete_container(self) -> Mutation[DeleteContainerInput, ContainerDeleteResult]:
        return self._delete_container

    def list_blobs(self) -> Query[ListBlobsInput, BlobsPage]:
        return self._list_blobs

    def put_blob(self) -> Mutation[PutBlobInput, BlobWriteResult]:
        return self._put_blob

    def delete_blob(self) -> Mutation[DeleteBlobInput, BlobDeleteResult]:
        return self._delete_blob

    def get_blob(self) -> Query[GetBlobInput, BlobDownload]:
        return self._get_blob

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "microsoft_azure_blob.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Azure Blob Storage connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.microsoft_azure_blob.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Azure Blob Storage client is required")
    return Connection(reference, client.list_containers(), client.get_container(), client.create_container(), client.delete_container(), client.list_blobs(), client.put_blob(), client.delete_blob(), client.get_blob(), client)

setattr(new_connection, '__module__', 'dex_connectors.microsoft_azure_blob.connection')


def new_connection_with_operations(
    list_containers: Query[ListContainersInput, ContainersPage],
    get_container: Query[GetContainerInput, ContainerProperties],
    create_container: Mutation[CreateContainerInput, ContainerWriteResult],
    delete_container: Mutation[DeleteContainerInput, ContainerDeleteResult],
    list_blobs: Query[ListBlobsInput, BlobsPage],
    put_blob: Mutation[PutBlobInput, BlobWriteResult],
    delete_blob: Mutation[DeleteBlobInput, BlobDeleteResult],
    get_blob: Query[GetBlobInput, BlobDownload],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_containers, get_container, create_container, delete_container, list_blobs, put_blob, delete_blob, get_blob)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.microsoft_azure_blob.connection')


class CredentialMaterialError(ValueError):
    "Stored Azure Blob Storage credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Azure Blob Storage stored credential does not match the connector credential fields")
        if set(material) - set(('account_key',)):
            raise CredentialMaterialError("Azure Blob Storage stored credential does not match the connector credential fields")
        account_key = material.get("account_key")
        if account_key is not None and not (isinstance(account_key, str)):
            raise CredentialMaterialError("Azure Blob Storage credential account_key has an invalid type")
        if not account_key:
            raise CredentialMaterialError("Azure Blob Storage credential account_key is required")
        return Credentials(SecretString(account_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Azure Blob Storage connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Azure Blob Storage project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Azure Blob Storage project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.microsoft_azure_blob.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"accountName", "endpoint", "timeout", "maxResponseBytes", "listPageSize"}:
        raise ValueError("Azure Blob Storage configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "accountName" in value:
        account_name = value["accountName"]
        if not (isinstance(account_name, str)):
            raise ValueError("Azure Blob Storage configuration accountName has an invalid type")
        config_arguments['account_name'] = account_name
    else:
        raise ValueError("Azure Blob Storage configuration accountName is required")
    if "endpoint" in value:
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Azure Blob Storage configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    else:
        config_arguments['endpoint'] = ''
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Azure Blob Storage configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Azure Blob Storage configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "listPageSize" in value:
        list_page_size = value["listPageSize"]
        if not (type(list_page_size) is int):
            raise ValueError("Azure Blob Storage configuration listPageSize has an invalid type")
        config_arguments['list_page_size'] = list_page_size
    return Config(**config_arguments)
