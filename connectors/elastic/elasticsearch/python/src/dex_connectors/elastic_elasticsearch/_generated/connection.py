# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_DOCUMENT_DEFINITION, CREATE_INDEX_DEFINITION, DELETE_DOCUMENT_DEFINITION, DELETE_INDEX_DEFINITION, GET_DOCUMENT_DEFINITION, GET_INDEX_DEFINITION, INDEX_DOCUMENT_DEFINITION, LIST_INDICES_DEFINITION, SEARCH_DOCUMENTS_DEFINITION, UPDATE_DOCUMENT_DEFINITION
from ..models import CreateDocumentInput, DeleteDocumentInput, DeletedDocument, GetDocumentInput, IndexDetails, IndexDocumentInput, IndexList, IndexNameInput, IndexResult, IndexedDocument, ListIndicesInput, RetrievedDocument, SearchDocumentsInput, SearchPage, UpdateDocumentInput

class Connection:

    __slots__ = ('_create_index', '_delete_index', '_get_index', '_list_indices', '_get_document', '_index_document', '_create_document', '_update_document', '_delete_document', '_search_documents', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_index: Mutation[IndexNameInput, IndexResult],
        delete_index: Mutation[IndexNameInput, IndexResult],
        get_index: Query[IndexNameInput, IndexDetails],
        list_indices: Query[ListIndicesInput, IndexList],
        get_document: Query[GetDocumentInput, RetrievedDocument],
        index_document: Mutation[IndexDocumentInput, IndexedDocument],
        create_document: Mutation[CreateDocumentInput, IndexedDocument],
        update_document: Mutation[UpdateDocumentInput, IndexedDocument],
        delete_document: Mutation[DeleteDocumentInput, DeletedDocument],
        search_documents: Query[SearchDocumentsInput, SearchPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_index is None or delete_index is None or get_index is None or list_indices is None or get_document is None or index_document is None or create_document is None or update_document is None or delete_document is None or search_documents is None:
            raise ValueError("Elasticsearch connection provider and operations are required")
        if create_index.definition().operation != CREATE_INDEX_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if delete_index.definition().operation != DELETE_INDEX_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if get_index.definition().operation != GET_INDEX_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if list_indices.definition().operation != LIST_INDICES_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if get_document.definition().operation != GET_DOCUMENT_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if index_document.definition().operation != INDEX_DOCUMENT_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if create_document.definition().operation != CREATE_DOCUMENT_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if update_document.definition().operation != UPDATE_DOCUMENT_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if delete_document.definition().operation != DELETE_DOCUMENT_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        if search_documents.definition().operation != SEARCH_DOCUMENTS_DEFINITION.operation:
            raise ValueError("Elasticsearch connection operation identity differs")
        self.reference = reference
        self._create_index = create_index
        self._delete_index = delete_index
        self._get_index = get_index
        self._list_indices = list_indices
        self._get_document = get_document
        self._index_document = index_document
        self._create_document = create_document
        self._update_document = update_document
        self._delete_document = delete_document
        self._search_documents = search_documents
        self._client = client

    def create_index(self) -> Mutation[IndexNameInput, IndexResult]:
        return self._create_index

    def delete_index(self) -> Mutation[IndexNameInput, IndexResult]:
        return self._delete_index

    def get_index(self) -> Query[IndexNameInput, IndexDetails]:
        return self._get_index

    def list_indices(self) -> Query[ListIndicesInput, IndexList]:
        return self._list_indices

    def get_document(self) -> Query[GetDocumentInput, RetrievedDocument]:
        return self._get_document

    def index_document(self) -> Mutation[IndexDocumentInput, IndexedDocument]:
        return self._index_document

    def create_document(self) -> Mutation[CreateDocumentInput, IndexedDocument]:
        return self._create_document

    def update_document(self) -> Mutation[UpdateDocumentInput, IndexedDocument]:
        return self._update_document

    def delete_document(self) -> Mutation[DeleteDocumentInput, DeletedDocument]:
        return self._delete_document

    def search_documents(self) -> Query[SearchDocumentsInput, SearchPage]:
        return self._search_documents

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "elastic_elasticsearch.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Elasticsearch connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.elastic_elasticsearch.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Elasticsearch client is required")
    return Connection(reference, client.create_index(), client.delete_index(), client.get_index(), client.list_indices(), client.get_document(), client.index_document(), client.create_document(), client.update_document(), client.delete_document(), client.search_documents(), client)

setattr(new_connection, '__module__', 'dex_connectors.elastic_elasticsearch.connection')


def new_connection_with_operations(
    create_index: Mutation[IndexNameInput, IndexResult],
    delete_index: Mutation[IndexNameInput, IndexResult],
    get_index: Query[IndexNameInput, IndexDetails],
    list_indices: Query[ListIndicesInput, IndexList],
    get_document: Query[GetDocumentInput, RetrievedDocument],
    index_document: Mutation[IndexDocumentInput, IndexedDocument],
    create_document: Mutation[CreateDocumentInput, IndexedDocument],
    update_document: Mutation[UpdateDocumentInput, IndexedDocument],
    delete_document: Mutation[DeleteDocumentInput, DeletedDocument],
    search_documents: Query[SearchDocumentsInput, SearchPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_index, delete_index, get_index, list_indices, get_document, index_document, create_document, update_document, delete_document, search_documents)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.elastic_elasticsearch.connection')


class CredentialMaterialError(ValueError):
    "Stored Elasticsearch credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Elasticsearch stored credential does not match the connector credential fields")
        if set(material) - set(('username', 'password')):
            raise CredentialMaterialError("Elasticsearch stored credential does not match the connector credential fields")
        username = material.get("username")
        if username is not None and not (isinstance(username, str)):
            raise CredentialMaterialError("Elasticsearch credential username has an invalid type")
        password = material.get("password")
        if password is not None and not (isinstance(password, str)):
            raise CredentialMaterialError("Elasticsearch credential password has an invalid type")
        if not username:
            raise CredentialMaterialError("Elasticsearch credential username is required")
        if not password:
            raise CredentialMaterialError("Elasticsearch credential password is required")
        return Credentials(username, SecretString(password))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Elasticsearch connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Elasticsearch project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Elasticsearch project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.elastic_elasticsearch.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"clusterUrl", "timeout", "maxResponseBytes", "maxDocumentBytes"}:
        raise ValueError("Elasticsearch configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "clusterUrl" in value:
        cluster_url = value["clusterUrl"]
        if not (isinstance(cluster_url, str)):
            raise ValueError("Elasticsearch configuration clusterUrl has an invalid type")
        config_arguments['cluster_url'] = cluster_url
    else:
        raise ValueError("Elasticsearch configuration clusterUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Elasticsearch configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Elasticsearch configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "maxDocumentBytes" in value:
        max_document_bytes = value["maxDocumentBytes"]
        if not (type(max_document_bytes) is int):
            raise ValueError("Elasticsearch configuration maxDocumentBytes has an invalid type")
        config_arguments['max_document_bytes'] = max_document_bytes
    return Config(**config_arguments)
