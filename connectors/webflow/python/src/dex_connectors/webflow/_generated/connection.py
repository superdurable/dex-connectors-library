# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_COLLECTION_DEFINITION, GET_COLLECTION_ITEM_DEFINITION, GET_LIVE_COLLECTION_ITEM_DEFINITION, LIST_COLLECTIONS_DEFINITION, LIST_COLLECTION_ITEMS_DEFINITION, LIST_LIVE_COLLECTION_ITEMS_DEFINITION
from ..models import GetCollectionInput, GetCollectionItemInput, GetCollectionItemOutput, GetCollectionOutput, ListCollectionItemsInput, ListCollectionItemsOutput, ListCollectionsInput, ListCollectionsOutput

class Connection:

    __slots__ = ('_list_collection_items', '_get_collection_item', '_list_collections', '_get_collection', '_list_live_collection_items', '_get_live_collection_item', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_collection_items: Query[ListCollectionItemsInput, ListCollectionItemsOutput],
        get_collection_item: Query[GetCollectionItemInput, GetCollectionItemOutput],
        list_collections: Query[ListCollectionsInput, ListCollectionsOutput],
        get_collection: Query[GetCollectionInput, GetCollectionOutput],
        list_live_collection_items: Query[ListCollectionItemsInput, ListCollectionItemsOutput],
        get_live_collection_item: Query[GetCollectionItemInput, GetCollectionItemOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_collection_items is None or get_collection_item is None or list_collections is None or get_collection is None or list_live_collection_items is None or get_live_collection_item is None:
            raise ValueError("Webflow connection provider and operations are required")
        if list_collection_items.definition().operation != LIST_COLLECTION_ITEMS_DEFINITION.operation:
            raise ValueError("Webflow connection operation identity differs")
        if get_collection_item.definition().operation != GET_COLLECTION_ITEM_DEFINITION.operation:
            raise ValueError("Webflow connection operation identity differs")
        if list_collections.definition().operation != LIST_COLLECTIONS_DEFINITION.operation:
            raise ValueError("Webflow connection operation identity differs")
        if get_collection.definition().operation != GET_COLLECTION_DEFINITION.operation:
            raise ValueError("Webflow connection operation identity differs")
        if list_live_collection_items.definition().operation != LIST_LIVE_COLLECTION_ITEMS_DEFINITION.operation:
            raise ValueError("Webflow connection operation identity differs")
        if get_live_collection_item.definition().operation != GET_LIVE_COLLECTION_ITEM_DEFINITION.operation:
            raise ValueError("Webflow connection operation identity differs")
        self.reference = reference
        self._list_collection_items = list_collection_items
        self._get_collection_item = get_collection_item
        self._list_collections = list_collections
        self._get_collection = get_collection
        self._list_live_collection_items = list_live_collection_items
        self._get_live_collection_item = get_live_collection_item
        self._client = client

    def list_collection_items(self) -> Query[ListCollectionItemsInput, ListCollectionItemsOutput]:
        return self._list_collection_items

    def get_collection_item(self) -> Query[GetCollectionItemInput, GetCollectionItemOutput]:
        return self._get_collection_item

    def list_collections(self) -> Query[ListCollectionsInput, ListCollectionsOutput]:
        return self._list_collections

    def get_collection(self) -> Query[GetCollectionInput, GetCollectionOutput]:
        return self._get_collection

    def list_live_collection_items(self) -> Query[ListCollectionItemsInput, ListCollectionItemsOutput]:
        return self._list_live_collection_items

    def get_live_collection_item(self) -> Query[GetCollectionItemInput, GetCollectionItemOutput]:
        return self._get_live_collection_item

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "webflow.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Webflow connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.webflow.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Webflow client is required")
    return Connection(reference, client.list_collection_items(), client.get_collection_item(), client.list_collections(), client.get_collection(), client.list_live_collection_items(), client.get_live_collection_item(), client)

setattr(new_connection, '__module__', 'dex_connectors.webflow.connection')


def new_connection_with_operations(
    list_collection_items: Query[ListCollectionItemsInput, ListCollectionItemsOutput],
    get_collection_item: Query[GetCollectionItemInput, GetCollectionItemOutput],
    list_collections: Query[ListCollectionsInput, ListCollectionsOutput],
    get_collection: Query[GetCollectionInput, GetCollectionOutput],
    list_live_collection_items: Query[ListCollectionItemsInput, ListCollectionItemsOutput],
    get_live_collection_item: Query[GetCollectionItemInput, GetCollectionItemOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_collection_items, get_collection_item, list_collections, get_collection, list_live_collection_items, get_live_collection_item)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.webflow.connection')


class CredentialMaterialError(ValueError):
    "Stored Webflow credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Webflow stored credential does not match the connector credential fields")
        if set(material) - set(('site_token',)):
            raise CredentialMaterialError("Webflow stored credential does not match the connector credential fields")
        site_token = material.get("site_token")
        if site_token is not None and not (isinstance(site_token, str)):
            raise CredentialMaterialError("Webflow credential site_token has an invalid type")
        if not site_token:
            raise CredentialMaterialError("Webflow credential site_token is required")
        return Credentials(SecretString(site_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Webflow connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Webflow project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Webflow project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.webflow.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Webflow configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Webflow configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Webflow configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Webflow configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
