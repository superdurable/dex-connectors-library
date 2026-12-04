# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CLEAR_NAMESPACE_DEFINITION, DELETE_VECTORS_DEFINITION, DESCRIBE_INDEX_STATS_DEFINITION, FETCH_VECTORS_DEFINITION, LIST_VECTOR_IDS_DEFINITION, QUERY_VECTORS_DEFINITION, UPDATE_VECTOR_DEFINITION, UPSERT_VECTORS_DEFINITION
from ..models import ClearNamespaceInput, DeleteVectorsInput, DescribeIndexStatsInput, FetchVectorsInput, FetchedVectors, IndexStats, ListVectorIDsInput, QueryVectorsInput, QueryVectorsOutput, UpdateVectorInput, UpsertVectorsInput, UpsertVectorsOutput, VectorAction, VectorIDPage

class Connection:

    __slots__ = ('_upsert_vectors', '_query_vectors', '_fetch_vectors', '_list_vector_ids', '_describe_index_stats', '_update_vector', '_delete_vectors', '_clear_namespace', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        upsert_vectors: Mutation[UpsertVectorsInput, UpsertVectorsOutput],
        query_vectors: Query[QueryVectorsInput, QueryVectorsOutput],
        fetch_vectors: Query[FetchVectorsInput, FetchedVectors],
        list_vector_ids: Query[ListVectorIDsInput, VectorIDPage],
        describe_index_stats: Query[DescribeIndexStatsInput, IndexStats],
        update_vector: Mutation[UpdateVectorInput, VectorAction],
        delete_vectors: Mutation[DeleteVectorsInput, VectorAction],
        clear_namespace: Mutation[ClearNamespaceInput, VectorAction],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or upsert_vectors is None or query_vectors is None or fetch_vectors is None or list_vector_ids is None or describe_index_stats is None or update_vector is None or delete_vectors is None or clear_namespace is None:
            raise ValueError("Pinecone connection provider and operations are required")
        if upsert_vectors.definition().operation != UPSERT_VECTORS_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        if query_vectors.definition().operation != QUERY_VECTORS_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        if fetch_vectors.definition().operation != FETCH_VECTORS_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        if list_vector_ids.definition().operation != LIST_VECTOR_IDS_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        if describe_index_stats.definition().operation != DESCRIBE_INDEX_STATS_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        if update_vector.definition().operation != UPDATE_VECTOR_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        if delete_vectors.definition().operation != DELETE_VECTORS_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        if clear_namespace.definition().operation != CLEAR_NAMESPACE_DEFINITION.operation:
            raise ValueError("Pinecone connection operation identity differs")
        self.reference = reference
        self._upsert_vectors = upsert_vectors
        self._query_vectors = query_vectors
        self._fetch_vectors = fetch_vectors
        self._list_vector_ids = list_vector_ids
        self._describe_index_stats = describe_index_stats
        self._update_vector = update_vector
        self._delete_vectors = delete_vectors
        self._clear_namespace = clear_namespace
        self._client = client

    def upsert_vectors(self) -> Mutation[UpsertVectorsInput, UpsertVectorsOutput]:
        return self._upsert_vectors

    def query_vectors(self) -> Query[QueryVectorsInput, QueryVectorsOutput]:
        return self._query_vectors

    def fetch_vectors(self) -> Query[FetchVectorsInput, FetchedVectors]:
        return self._fetch_vectors

    def list_vector_ids(self) -> Query[ListVectorIDsInput, VectorIDPage]:
        return self._list_vector_ids

    def describe_index_stats(self) -> Query[DescribeIndexStatsInput, IndexStats]:
        return self._describe_index_stats

    def update_vector(self) -> Mutation[UpdateVectorInput, VectorAction]:
        return self._update_vector

    def delete_vectors(self) -> Mutation[DeleteVectorsInput, VectorAction]:
        return self._delete_vectors

    def clear_namespace(self) -> Mutation[ClearNamespaceInput, VectorAction]:
        return self._clear_namespace

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "pinecone.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Pinecone connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.pinecone.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Pinecone client is required")
    return Connection(reference, client.upsert_vectors(), client.query_vectors(), client.fetch_vectors(), client.list_vector_ids(), client.describe_index_stats(), client.update_vector(), client.delete_vectors(), client.clear_namespace(), client)

setattr(new_connection, '__module__', 'dex_connectors.pinecone.connection')


def new_connection_with_operations(
    upsert_vectors: Mutation[UpsertVectorsInput, UpsertVectorsOutput],
    query_vectors: Query[QueryVectorsInput, QueryVectorsOutput],
    fetch_vectors: Query[FetchVectorsInput, FetchedVectors],
    list_vector_ids: Query[ListVectorIDsInput, VectorIDPage],
    describe_index_stats: Query[DescribeIndexStatsInput, IndexStats],
    update_vector: Mutation[UpdateVectorInput, VectorAction],
    delete_vectors: Mutation[DeleteVectorsInput, VectorAction],
    clear_namespace: Mutation[ClearNamespaceInput, VectorAction],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, upsert_vectors, query_vectors, fetch_vectors, list_vector_ids, describe_index_stats, update_vector, delete_vectors, clear_namespace)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.pinecone.connection')


class CredentialMaterialError(ValueError):
    "Stored Pinecone credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Pinecone stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Pinecone stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Pinecone credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Pinecone credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Pinecone connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Pinecone project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Pinecone project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.pinecone.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Pinecone configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Pinecone configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Pinecone configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Pinecone configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Pinecone configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
