# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, PROVIDER, CREATE_FILE_SEARCH_STORE_DEFINITION, DELETE_FILE_SEARCH_STORE_DEFINITION, GENERATE_CONTENT_DEFINITION, GET_FILE_SEARCH_STORE_DEFINITION, LIST_FILE_SEARCH_STORES_DEFINITION
from ..models import CreateFileSearchStoreInput, DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput, FileSearchStore, FileSearchStoresPage, GenerateContentRequest, GenerateContentResponse, GetFileSearchStoreInput, ListFileSearchStoresInput

class Connection:

    __slots__ = ('_generate_content', '_list_file_search_stores', '_get_file_search_store', '_create_file_search_store', '_delete_file_search_store', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        generate_content: Query[GenerateContentRequest, GenerateContentResponse],
        list_file_search_stores: Query[ListFileSearchStoresInput, FileSearchStoresPage],
        get_file_search_store: Query[GetFileSearchStoreInput, FileSearchStore],
        create_file_search_store: Mutation[CreateFileSearchStoreInput, FileSearchStore],
        delete_file_search_store: Mutation[DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != PROVIDER or generate_content is None or list_file_search_stores is None or get_file_search_store is None or create_file_search_store is None or delete_file_search_store is None:
            raise ValueError("Gemini connection provider and operations are required")
        if generate_content.definition().operation != GENERATE_CONTENT_DEFINITION.operation:
            raise ValueError("Gemini connection operation identity differs")
        if list_file_search_stores.definition().operation != LIST_FILE_SEARCH_STORES_DEFINITION.operation:
            raise ValueError("Gemini connection operation identity differs")
        if get_file_search_store.definition().operation != GET_FILE_SEARCH_STORE_DEFINITION.operation:
            raise ValueError("Gemini connection operation identity differs")
        if create_file_search_store.definition().operation != CREATE_FILE_SEARCH_STORE_DEFINITION.operation:
            raise ValueError("Gemini connection operation identity differs")
        if delete_file_search_store.definition().operation != DELETE_FILE_SEARCH_STORE_DEFINITION.operation:
            raise ValueError("Gemini connection operation identity differs")
        self.reference = reference
        self._generate_content = generate_content
        self._list_file_search_stores = list_file_search_stores
        self._get_file_search_store = get_file_search_store
        self._create_file_search_store = create_file_search_store
        self._delete_file_search_store = delete_file_search_store
        self._client = client

    def generate_content(self) -> Query[GenerateContentRequest, GenerateContentResponse]:
        return self._generate_content

    def list_file_search_stores(self) -> Query[ListFileSearchStoresInput, FileSearchStoresPage]:
        return self._list_file_search_stores

    def get_file_search_store(self) -> Query[GetFileSearchStoreInput, FileSearchStore]:
        return self._get_file_search_store

    def create_file_search_store(self) -> Mutation[CreateFileSearchStoreInput, FileSearchStore]:
        return self._create_file_search_store

    def delete_file_search_store(self) -> Mutation[DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput]:
        return self._delete_file_search_store

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_gemini.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Gemini connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_gemini.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Gemini client is required")
    return Connection(reference, client.generate_content(), client.list_file_search_stores(), client.get_file_search_store(), client.create_file_search_store(), client.delete_file_search_store(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_gemini.connection')


def new_connection_with_operations(
    generate_content: Query[GenerateContentRequest, GenerateContentResponse],
    list_file_search_stores: Query[ListFileSearchStoresInput, FileSearchStoresPage],
    get_file_search_store: Query[GetFileSearchStoreInput, FileSearchStore],
    create_file_search_store: Mutation[CreateFileSearchStoreInput, FileSearchStore],
    delete_file_search_store: Mutation[DeleteFileSearchStoreInput, DeleteFileSearchStoreOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, generate_content, list_file_search_stores, get_file_search_store, create_file_search_store, delete_file_search_store)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_gemini.connection')


class CredentialMaterialError(ValueError):
    "Stored Gemini credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Gemini stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Gemini stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Gemini credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Gemini credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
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

setattr(new_project_connection, '__module__', 'dex_connectors.google_gemini.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"model", "endpoint", "maxResponseBytes"}:
        raise ValueError("Gemini configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "model" in value:
        model = value["model"]
        if not (isinstance(model, str)):
            raise ValueError("Gemini configuration model has an invalid type")
        config_arguments['model'] = model
    if "endpoint" in value:
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Gemini configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Gemini configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
