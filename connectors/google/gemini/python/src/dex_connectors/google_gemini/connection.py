# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Gemini connection and project credential binding."""

from typing import Any

import httpx
from dex_connectors.sdk import Call, ConnectionRef, Mutation, Query, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ._generated.definitions import (
    CREATE_FILE_SEARCH_STORE_DEFINITION,
    DELETE_FILE_SEARCH_STORE_DEFINITION,
    GET_FILE_SEARCH_STORE_DEFINITION,
    LIST_FILE_SEARCH_STORES_DEFINITION,
)
from .client import CONNECTOR_ID, GENERATE_CONTENT_DEFINITION, PROVIDER, Client, Config, Credentials
from .models import (
    CreateFileSearchStoreInput,
    DeleteFileSearchStoreInput,
    DeleteFileSearchStoreOutput,
    FileSearchStore,
    FileSearchStoresPage,
    GenerateContentRequest,
    GenerateContentResponse,
    GetFileSearchStoreInput,
    ListFileSearchStoresInput,
)


class Connection:
    """Nonserializable Gemini operation binding for a named project connection."""

    __slots__ = ("_delete", "_create", "_list", "_get", "_generate_content", "_client", "reference")

    def __init__(
        self,
        reference: ConnectionRef,
        generate_content: Query[GenerateContentRequest, GenerateContentResponse],
        client: Client | None = None,
        *,
        create_file_search_store: Mutation[CreateFileSearchStoreInput, FileSearchStore] | None = None,
        delete_file_search_store: Mutation[DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput]
        | None = None,
        list_file_search_stores: Query[ListFileSearchStoresInput, FileSearchStoresPage] | None = None,
        get_file_search_store: Query[GetFileSearchStoreInput, FileSearchStore] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != PROVIDER or generate_content is None:
            raise ValueError("Gemini connection provider and operation are required")
        if generate_content.definition().operation != GENERATE_CONTENT_DEFINITION.operation:
            raise ValueError("Gemini connection operation identity differs")
        if (
            list_file_search_stores
            and list_file_search_stores.definition().operation != LIST_FILE_SEARCH_STORES_DEFINITION.operation
        ):
            raise ValueError("Gemini listing operation identity differs")
        if (
            get_file_search_store
            and get_file_search_store.definition().operation != GET_FILE_SEARCH_STORE_DEFINITION.operation
        ):
            raise ValueError("Gemini lookup operation identity differs")
        if (
            create_file_search_store
            and create_file_search_store.definition().operation
            != CREATE_FILE_SEARCH_STORE_DEFINITION.operation
        ):
            raise ValueError("Gemini create operation identity differs")
        self._create = create_file_search_store or (client.create_file_search_store() if client else None)
        if (
            delete_file_search_store
            and delete_file_search_store.definition().operation
            != DELETE_FILE_SEARCH_STORE_DEFINITION.operation
        ):
            raise ValueError("Gemini delete operation identity differs")
        self._delete = delete_file_search_store or (client.delete_file_search_store() if client else None)
        self.reference = reference
        self._generate_content = generate_content
        self._client = client
        self._list = list_file_search_stores or (client.list_file_search_stores() if client else None)
        self._get = get_file_search_store or (client.get_file_search_store() if client else None)

    def generate_content(self) -> Query[GenerateContentRequest, GenerateContentResponse]:
        """Return the generateContent Query used by an application Step."""
        return self._generate_content

    def create_file_search_store(self) -> Mutation[CreateFileSearchStoreInput, FileSearchStore]:
        """Return the bound create Mutation."""
        if self._create is None:
            raise ValueError("File Search create operation is unbound")
        return self._create

    def delete_file_search_store(self) -> Mutation[DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput]:
        """Return the bound delete Mutation."""
        if self._delete is None:
            raise ValueError("File Search delete operation is unbound")
        return self._delete

    def list_file_search_stores(self) -> Query[ListFileSearchStoresInput, FileSearchStoresPage]:
        """Return the bound listing Query."""
        if self._list is None:
            raise ValueError("File Search listing is unbound")
        return self._list

    def get_file_search_store(self) -> Query[GetFileSearchStoreInput, FileSearchStore]:
        """Return the bound lookup Query."""
        if self._get is None:
            raise ValueError("File Search lookup is unbound")
        return self._get

    async def aclose(self) -> None:
        """Close the owned provider transport after Worker shutdown."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        """Keep provider transport and credentials out of logs."""
        return "gemini.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        """Prevent a live connection from entering durable Flow state."""
        raise TypeError("Gemini connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind a client to an explicit logical connection reference."""
    if client is None:
        raise ValueError("Gemini client is required")
    return Connection(reference, client.generate_content(), client)


def new_connection_with_operations(
    generate_content: Query[GenerateContentRequest, GenerateContentResponse],
    reference: ConnectionRef,
    *,
    create_file_search_store: Mutation[CreateFileSearchStoreInput, FileSearchStore] | None = None,
    delete_file_search_store: Mutation[DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput] | None = None,
    list_file_search_stores: Query[ListFileSearchStoresInput, FileSearchStoresPage] | None = None,
    get_file_search_store: Query[GetFileSearchStoreInput, FileSearchStore] | None = None,
) -> Connection:
    """Bind scripted queries to an explicit logical connection."""
    return Connection(
        reference,
        generate_content,
        create_file_search_store=create_file_search_store,
        delete_file_search_store=delete_file_search_store,
        list_file_search_stores=list_file_search_stores,
        get_file_search_store=get_file_search_store,
    )


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        value = material.get("api_key")
        if not isinstance(value, str) or not value:
            raise ValueError("Gemini credential api_key is required")
        return Credentials(SecretString(value))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Open declared ordinary settings and resolve the current API key per call."""
    if project is None:
        raise ValueError("Gemini connection requires loaded project configuration")
    reference = ConnectionRef(PROVIDER, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Gemini project connection is missing or duplicated")
    if matching[0].provider != PROVIDER:
        raise ValueError("Gemini project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"model", "endpoint", "maxResponseBytes"}:
        raise ValueError("Gemini configuration has unknown fields")
    model = value.get("model", "")
    endpoint = value.get("endpoint", "")
    max_response_bytes = value.get("maxResponseBytes", 0)
    if not isinstance(model, str) or not isinstance(endpoint, str):
        raise ValueError("Gemini configuration model and endpoint must be strings")
    if type(max_response_bytes) is not int:
        raise ValueError("Gemini configuration maxResponseBytes must be an integer")
    return Config(model, endpoint, max_response_bytes)
