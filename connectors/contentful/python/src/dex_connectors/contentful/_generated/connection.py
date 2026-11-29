# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_ASSET_DEFINITION, GET_CONTENT_TYPE_DEFINITION, GET_ENTRY_DEFINITION, GET_SPACE_DEFINITION, LIST_ASSETS_DEFINITION, LIST_CONTENT_TYPES_DEFINITION, LIST_ENTRIES_DEFINITION, LIST_LOCALES_DEFINITION
from ..models import ContentfulPageInput, ContentfulReadOutput, GetAssetInput, GetContentTypeInput, GetEntryInput, GetEntryOutput, GetSpaceInput, ListEntriesInput, ListEntriesOutput

class Connection:

    __slots__ = ('_get_entry', '_list_entries', '_get_asset', '_list_assets', '_get_content_type', '_list_content_types', '_get_space', '_list_locales', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_entry: Query[GetEntryInput, GetEntryOutput],
        list_entries: Query[ListEntriesInput, ListEntriesOutput],
        get_asset: Query[GetAssetInput, ContentfulReadOutput],
        list_assets: Query[ContentfulPageInput, ContentfulReadOutput],
        get_content_type: Query[GetContentTypeInput, ContentfulReadOutput],
        list_content_types: Query[ContentfulPageInput, ContentfulReadOutput],
        get_space: Query[GetSpaceInput, ContentfulReadOutput],
        list_locales: Query[ContentfulPageInput, ContentfulReadOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_entry is None or list_entries is None or get_asset is None or list_assets is None or get_content_type is None or list_content_types is None or get_space is None or list_locales is None:
            raise ValueError("Contentful connection provider and operations are required")
        if get_entry.definition().operation != GET_ENTRY_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        if list_entries.definition().operation != LIST_ENTRIES_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        if get_asset.definition().operation != GET_ASSET_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        if list_assets.definition().operation != LIST_ASSETS_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        if get_content_type.definition().operation != GET_CONTENT_TYPE_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        if list_content_types.definition().operation != LIST_CONTENT_TYPES_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        if get_space.definition().operation != GET_SPACE_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        if list_locales.definition().operation != LIST_LOCALES_DEFINITION.operation:
            raise ValueError("Contentful connection operation identity differs")
        self.reference = reference
        self._get_entry = get_entry
        self._list_entries = list_entries
        self._get_asset = get_asset
        self._list_assets = list_assets
        self._get_content_type = get_content_type
        self._list_content_types = list_content_types
        self._get_space = get_space
        self._list_locales = list_locales
        self._client = client

    def get_entry(self) -> Query[GetEntryInput, GetEntryOutput]:
        return self._get_entry

    def list_entries(self) -> Query[ListEntriesInput, ListEntriesOutput]:
        return self._list_entries

    def get_asset(self) -> Query[GetAssetInput, ContentfulReadOutput]:
        return self._get_asset

    def list_assets(self) -> Query[ContentfulPageInput, ContentfulReadOutput]:
        return self._list_assets

    def get_content_type(self) -> Query[GetContentTypeInput, ContentfulReadOutput]:
        return self._get_content_type

    def list_content_types(self) -> Query[ContentfulPageInput, ContentfulReadOutput]:
        return self._list_content_types

    def get_space(self) -> Query[GetSpaceInput, ContentfulReadOutput]:
        return self._get_space

    def list_locales(self) -> Query[ContentfulPageInput, ContentfulReadOutput]:
        return self._list_locales

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "contentful.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Contentful connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.contentful.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Contentful client is required")
    return Connection(reference, client.get_entry(), client.list_entries(), client.get_asset(), client.list_assets(), client.get_content_type(), client.list_content_types(), client.get_space(), client.list_locales(), client)

setattr(new_connection, '__module__', 'dex_connectors.contentful.connection')


def new_connection_with_operations(
    get_entry: Query[GetEntryInput, GetEntryOutput],
    list_entries: Query[ListEntriesInput, ListEntriesOutput],
    get_asset: Query[GetAssetInput, ContentfulReadOutput],
    list_assets: Query[ContentfulPageInput, ContentfulReadOutput],
    get_content_type: Query[GetContentTypeInput, ContentfulReadOutput],
    list_content_types: Query[ContentfulPageInput, ContentfulReadOutput],
    get_space: Query[GetSpaceInput, ContentfulReadOutput],
    list_locales: Query[ContentfulPageInput, ContentfulReadOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_entry, list_entries, get_asset, list_assets, get_content_type, list_content_types, get_space, list_locales)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.contentful.connection')


class CredentialMaterialError(ValueError):
    "Stored Contentful credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Contentful stored credential does not match the connector credential fields")
        if set(material) - set(('delivery_token',)):
            raise CredentialMaterialError("Contentful stored credential does not match the connector credential fields")
        delivery_token = material.get("delivery_token")
        if delivery_token is not None and not (isinstance(delivery_token, str)):
            raise CredentialMaterialError("Contentful credential delivery_token has an invalid type")
        if not delivery_token:
            raise CredentialMaterialError("Contentful credential delivery_token is required")
        return Credentials(SecretString(delivery_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Contentful connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Contentful project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Contentful project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.contentful.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Contentful configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Contentful configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Contentful configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Contentful configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
