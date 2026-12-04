# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ..client import Client, Config
from .definitions import CONNECTOR_ID, DISCOVER_FEEDS_DEFINITION, READ_FEED_DEFINITION, READ_PAGE_DEFINITION, READ_PAGE_METADATA_DEFINITION, READ_SITEMAP_DEFINITION
from ..models import DiscoverFeedsInput, DiscoveredFeeds, Feed, Page, PageMetadata, ReadFeedInput, ReadPageInput, ReadPageMetadataInput, ReadSitemapInput, Sitemap

class Connection:

    __slots__ = ('_read_feed', '_discover_feeds', '_read_sitemap', '_read_page_metadata', '_read_page', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        read_feed: Query[ReadFeedInput, Feed],
        discover_feeds: Query[DiscoverFeedsInput, DiscoveredFeeds],
        read_sitemap: Query[ReadSitemapInput, Sitemap],
        read_page_metadata: Query[ReadPageMetadataInput, PageMetadata],
        read_page: Query[ReadPageInput, Page],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or read_feed is None or discover_feeds is None or read_sitemap is None or read_page_metadata is None or read_page is None:
            raise ValueError("Web Feeds connection provider and operations are required")
        if read_feed.definition().operation != READ_FEED_DEFINITION.operation:
            raise ValueError("Web Feeds connection operation identity differs")
        if discover_feeds.definition().operation != DISCOVER_FEEDS_DEFINITION.operation:
            raise ValueError("Web Feeds connection operation identity differs")
        if read_sitemap.definition().operation != READ_SITEMAP_DEFINITION.operation:
            raise ValueError("Web Feeds connection operation identity differs")
        if read_page_metadata.definition().operation != READ_PAGE_METADATA_DEFINITION.operation:
            raise ValueError("Web Feeds connection operation identity differs")
        if read_page.definition().operation != READ_PAGE_DEFINITION.operation:
            raise ValueError("Web Feeds connection operation identity differs")
        self.reference = reference
        self._read_feed = read_feed
        self._discover_feeds = discover_feeds
        self._read_sitemap = read_sitemap
        self._read_page_metadata = read_page_metadata
        self._read_page = read_page
        self._client = client

    def read_feed(self) -> Query[ReadFeedInput, Feed]:
        return self._read_feed

    def discover_feeds(self) -> Query[DiscoverFeedsInput, DiscoveredFeeds]:
        return self._discover_feeds

    def read_sitemap(self) -> Query[ReadSitemapInput, Sitemap]:
        return self._read_sitemap

    def read_page_metadata(self) -> Query[ReadPageMetadataInput, PageMetadata]:
        return self._read_page_metadata

    def read_page(self) -> Query[ReadPageInput, Page]:
        return self._read_page

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "superdurable_web_feed.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Web Feeds connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.superdurable_web_feed.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Web Feeds client is required")
    return Connection(reference, client.read_feed(), client.discover_feeds(), client.read_sitemap(), client.read_page_metadata(), client.read_page(), client)

setattr(new_connection, '__module__', 'dex_connectors.superdurable_web_feed.connection')


def new_connection_with_operations(
    read_feed: Query[ReadFeedInput, Feed],
    discover_feeds: Query[DiscoverFeedsInput, DiscoveredFeeds],
    read_sitemap: Query[ReadSitemapInput, Sitemap],
    read_page_metadata: Query[ReadPageMetadataInput, PageMetadata],
    read_page: Query[ReadPageInput, Page],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, read_feed, discover_feeds, read_sitemap, read_page_metadata, read_page)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.superdurable_web_feed.connection')


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Web Feeds connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Web Feeds project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Web Feeds project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.superdurable_web_feed.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"timeout", "maxDocumentBytes", "maxPageBytes", "userAgent"}:
        raise ValueError("Web Feeds configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Web Feeds configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxDocumentBytes" in value:
        max_document_bytes = value["maxDocumentBytes"]
        if not (type(max_document_bytes) is int):
            raise ValueError("Web Feeds configuration maxDocumentBytes has an invalid type")
        config_arguments['max_document_bytes'] = max_document_bytes
    if "maxPageBytes" in value:
        max_page_bytes = value["maxPageBytes"]
        if not (type(max_page_bytes) is int):
            raise ValueError("Web Feeds configuration maxPageBytes has an invalid type")
        config_arguments['max_page_bytes'] = max_page_bytes
    if "userAgent" in value:
        user_agent = value["userAgent"]
        if not (isinstance(user_agent, str)):
            raise ValueError("Web Feeds configuration userAgent has an invalid type")
        config_arguments['user_agent'] = user_agent
    return Config(**config_arguments)
