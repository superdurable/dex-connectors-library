# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Contentful client and mock bindings for a named Dex connection."""

from typing import Any as Any

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from ._generated import connection as generated
from ._generated import definitions
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import GET_ENTRY_DEFINITION as GET_ENTRY_DEFINITION
from .client import LIST_ENTRIES_DEFINITION as LIST_ENTRIES_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import (
    ContentfulPageInput,
    ContentfulReadOutput,
    GetAssetInput,
    GetContentTypeInput,
    GetSpaceInput,
)
from .models import GetEntryInput as GetEntryInput
from .models import GetEntryOutput as GetEntryOutput
from .models import ListEntriesInput as ListEntriesInput
from .models import ListEntriesOutput as ListEntriesOutput


class Connection:
    """Bind published delivery queries to a named connection."""

    __slots__ = (
        "reference",
        "_client",
        "_get_entry",
        "_list_entries",
        "_get_asset",
        "_list_assets",
        "_get_content_type",
        "_list_content_types",
        "_get_space",
        "_list_locales",
    )

    def __init__(
        self,
        reference: ConnectionRef,
        get_entry: Query[GetEntryInput, GetEntryOutput],
        list_entries: Query[ListEntriesInput, ListEntriesOutput],
        client: Client | None = None,
        *,
        get_asset: Query[GetAssetInput, ContentfulReadOutput] | None = None,
        list_assets: Query[ContentfulPageInput, ContentfulReadOutput] | None = None,
        get_content_type: Query[GetContentTypeInput, ContentfulReadOutput] | None = None,
        list_content_types: Query[ContentfulPageInput, ContentfulReadOutput] | None = None,
        get_space: Query[GetSpaceInput, ContentfulReadOutput] | None = None,
        list_locales: Query[ContentfulPageInput, ContentfulReadOutput] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_entry is None or list_entries is None:
            raise ValueError("Contentful connection provider and entry queries are required")
        if (
            get_entry is not None
            and get_entry.definition().operation != definitions.GET_ENTRY_DEFINITION.operation
        ):
            raise ValueError("Contentful getEntry operation identity differs")
        self._get_entry = get_entry
        if (
            list_entries is not None
            and list_entries.definition().operation != definitions.LIST_ENTRIES_DEFINITION.operation
        ):
            raise ValueError("Contentful listEntries operation identity differs")
        self._list_entries = list_entries
        if (
            get_asset is not None
            and get_asset.definition().operation != definitions.GET_ASSET_DEFINITION.operation
        ):
            raise ValueError("Contentful getAsset operation identity differs")
        self._get_asset = get_asset
        if (
            list_assets is not None
            and list_assets.definition().operation != definitions.LIST_ASSETS_DEFINITION.operation
        ):
            raise ValueError("Contentful listAssets operation identity differs")
        self._list_assets = list_assets
        if (
            get_content_type is not None
            and get_content_type.definition().operation != definitions.GET_CONTENT_TYPE_DEFINITION.operation
        ):
            raise ValueError("Contentful getContentType operation identity differs")
        self._get_content_type = get_content_type
        if (
            list_content_types is not None
            and list_content_types.definition().operation
            != definitions.LIST_CONTENT_TYPES_DEFINITION.operation
        ):
            raise ValueError("Contentful listContentTypes operation identity differs")
        self._list_content_types = list_content_types
        if (
            get_space is not None
            and get_space.definition().operation != definitions.GET_SPACE_DEFINITION.operation
        ):
            raise ValueError("Contentful getSpace operation identity differs")
        self._get_space = get_space
        if (
            list_locales is not None
            and list_locales.definition().operation != definitions.LIST_LOCALES_DEFINITION.operation
        ):
            raise ValueError("Contentful listLocales operation identity differs")
        self._list_locales = list_locales
        self._client = client
        self.reference = reference

    def get_entry(self) -> Query[GetEntryInput, GetEntryOutput]:
        """Return the bound getEntry query."""
        return self._get_entry

    def list_entries(self) -> Query[ListEntriesInput, ListEntriesOutput]:
        """Return the bound listEntries query."""
        return self._list_entries

    def get_asset(self) -> Query[GetAssetInput, ContentfulReadOutput]:
        """Return the bound getAsset query."""
        if self._get_asset is None:
            raise ValueError("Supply get_asset to bind this Step")
        return self._get_asset

    def list_assets(self) -> Query[ContentfulPageInput, ContentfulReadOutput]:
        """Return the bound listAssets query."""
        if self._list_assets is None:
            raise ValueError("Supply list_assets to bind this Step")
        return self._list_assets

    def get_content_type(self) -> Query[GetContentTypeInput, ContentfulReadOutput]:
        """Return the bound getContentType query."""
        if self._get_content_type is None:
            raise ValueError("Supply get_content_type to bind this Step")
        return self._get_content_type

    def list_content_types(self) -> Query[ContentfulPageInput, ContentfulReadOutput]:
        """Return the bound listContentTypes query."""
        if self._list_content_types is None:
            raise ValueError("Supply list_content_types to bind this Step")
        return self._list_content_types

    def get_space(self) -> Query[GetSpaceInput, ContentfulReadOutput]:
        """Return the bound getSpace query."""
        if self._get_space is None:
            raise ValueError("Supply get_space to bind this Step")
        return self._get_space

    def list_locales(self) -> Query[ContentfulPageInput, ContentfulReadOutput]:
        """Return the bound listLocales query."""
        if self._list_locales is None:
            raise ValueError("Supply list_locales to bind this Step")
        return self._list_locales

    async def aclose(self) -> None:
        """Close the connection's provider transport."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "contentful.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Contentful connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all client operations."""
    if client is None:
        raise ValueError("Contentful client is required")
    return Connection(
        reference,
        client.get_entry(),
        client.list_entries(),
        client,
        get_asset=client.get_asset(),
        list_assets=client.list_assets(),
        get_content_type=client.get_content_type(),
        list_content_types=client.list_content_types(),
        get_space=client.get_space(),
        list_locales=client.list_locales(),
    )


def new_connection_with_operations(
    get_entry: Query[GetEntryInput, GetEntryOutput],
    list_entries: Query[ListEntriesInput, ListEntriesOutput],
    reference: ConnectionRef,
    *,
    get_asset: Query[GetAssetInput, ContentfulReadOutput] | None = None,
    list_assets: Query[ContentfulPageInput, ContentfulReadOutput] | None = None,
    get_content_type: Query[GetContentTypeInput, ContentfulReadOutput] | None = None,
    list_content_types: Query[ContentfulPageInput, ContentfulReadOutput] | None = None,
    get_space: Query[GetSpaceInput, ContentfulReadOutput] | None = None,
    list_locales: Query[ContentfulPageInput, ContentfulReadOutput] | None = None,
) -> Connection:
    """Bind the supplied provider operations."""
    return Connection(
        reference,
        get_entry,
        list_entries,
        get_asset=get_asset,
        list_assets=list_assets,
        get_content_type=get_content_type,
        list_content_types=list_content_types,
        get_space=get_space,
        list_locales=list_locales,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load settings and resolve credentials per request."""
    bound = generated.new_project_connection(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.get_entry(),
        bound.list_entries(),
        bound._client,
        get_asset=bound.get_asset(),
        list_assets=bound.list_assets(),
        get_content_type=bound.get_content_type(),
        list_content_types=bound.list_content_types(),
        get_space=bound.get_space(),
        list_locales=bound.list_locales(),
    )
