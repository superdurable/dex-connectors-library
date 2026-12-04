# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Google Search Console connection and project credential binding."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import new_project_connection as _project_connection
from .client import Client
from .models import (
    GetSiteInput,
    GetSitemapInput,
    InspectURLInput,
    ListSitemapsInput,
    ListSitesInput,
    QuerySearchAnalyticsInput,
    SearchAnalyticsResult,
    Site,
    Sitemap,
    SitemapsPage,
    SitesPage,
    URLInspectionResult,
)


class Connection(_GeneratedConnection):
    """Bind Google Search Console Queries, preserving the original positional listSites binding."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        list_sites: Query[ListSitesInput, SitesPage],
        client: Client | None = None,
        *,
        get_site: Query[GetSiteInput, Site] | None = None,
        query_search_analytics: Query[QuerySearchAnalyticsInput, SearchAnalyticsResult] | None = None,
        list_sitemaps: Query[ListSitemapsInput, SitemapsPage] | None = None,
        get_sitemap: Query[GetSitemapInput, Sitemap] | None = None,
        inspect_url: Query[InspectURLInput, URLInspectionResult] | None = None,
    ) -> None:
        reference.validate()
        if (
            reference.provider != definitions.CONNECTOR_ID
            or list_sites is None
            or list_sites.definition().operation != definitions.LIST_SITES_DEFINITION.operation
        ):
            raise ValueError("Google Search Console connection requires the listSites Query and provider")
        self.reference = reference
        self._client = client
        self._list_sites = list_sites
        if get_site is None and client is not None:
            get_site = client.get_site()
        if get_site is not None:
            if get_site.definition().operation != definitions.GET_SITE_DEFINITION.operation:
                raise ValueError("incorrect get_site binding")
            self._get_site = get_site
        if query_search_analytics is None and client is not None:
            query_search_analytics = client.query_search_analytics()
        if query_search_analytics is not None:
            if (
                query_search_analytics.definition().operation
                != definitions.QUERY_SEARCH_ANALYTICS_DEFINITION.operation
            ):
                raise ValueError("incorrect query_search_analytics binding")
            self._query_search_analytics = query_search_analytics
        if list_sitemaps is None and client is not None:
            list_sitemaps = client.list_sitemaps()
        if list_sitemaps is not None:
            if list_sitemaps.definition().operation != definitions.LIST_SITEMAPS_DEFINITION.operation:
                raise ValueError("incorrect list_sitemaps binding")
            self._list_sitemaps = list_sitemaps
        if get_sitemap is None and client is not None:
            get_sitemap = client.get_sitemap()
        if get_sitemap is not None:
            if get_sitemap.definition().operation != definitions.GET_SITEMAP_DEFINITION.operation:
                raise ValueError("incorrect get_sitemap binding")
            self._get_sitemap = get_sitemap
        if inspect_url is None and client is not None:
            inspect_url = client.inspect_url()
        if inspect_url is not None:
            if inspect_url.definition().operation != definitions.INSPECT_URL_DEFINITION.operation:
                raise ValueError("incorrect inspect_url binding")
            self._inspect_url = inspect_url

    def get_site(self) -> Query[GetSiteInput, Site]:
        """Return the GetSite Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_get_site"):
            raise ValueError("get_site is not bound to this Google Search Console connection")
        return super().get_site()

    def query_search_analytics(self) -> Query[QuerySearchAnalyticsInput, SearchAnalyticsResult]:
        """Return the QuerySearchAnalytics Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_query_search_analytics"):
            raise ValueError("query_search_analytics is not bound to this Google Search Console connection")
        return super().query_search_analytics()

    def list_sitemaps(self) -> Query[ListSitemapsInput, SitemapsPage]:
        """Return the ListSitemaps Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_list_sitemaps"):
            raise ValueError("list_sitemaps is not bound to this Google Search Console connection")
        return super().list_sitemaps()

    def get_sitemap(self) -> Query[GetSitemapInput, Sitemap]:
        """Return the GetSitemap Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_get_sitemap"):
            raise ValueError("get_sitemap is not bound to this Google Search Console connection")
        return super().get_sitemap()

    def inspect_url(self) -> Query[InspectURLInput, URLInspectionResult]:
        """Return the InspectURL Query, raising ValueError if it was omitted."""
        if not hasattr(self, "_inspect_url"):
            raise ValueError("inspect_url is not bound to this Google Search Console connection")
        return super().inspect_url()


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all Google Search Console Queries and close their client when the connection closes."""
    if client is None:
        raise ValueError("Google Search Console client is required")
    return Connection(reference, client.list_sites(), client)


def new_connection_with_operations(
    list_sites: Query[ListSitesInput, SitesPage],
    reference: ConnectionRef,
    *,
    get_site: Query[GetSiteInput, Site] | None = None,
    query_search_analytics: Query[QuerySearchAnalyticsInput, SearchAnalyticsResult] | None = None,
    list_sitemaps: Query[ListSitemapsInput, SitemapsPage] | None = None,
    get_sitemap: Query[GetSitemapInput, Sitemap] | None = None,
    inspect_url: Query[InspectURLInput, URLInspectionResult] | None = None,
) -> Connection:
    """Bind supplied Queries. Only the original listSites binding is required."""
    return Connection(
        reference,
        list_sites,
        get_site=get_site,
        query_search_analytics=query_search_analytics,
        list_sitemaps=list_sitemaps,
        get_sitemap=get_sitemap,
        inspect_url=inspect_url,
    )


class _ProjectConnection(Connection):
    def __init__(self, bound: _GeneratedConnection) -> None:
        super().__init__(
            bound.reference,
            bound.list_sites(),
            get_site=bound.get_site(),
            query_search_analytics=bound.query_search_analytics(),
            list_sitemaps=bound.list_sitemaps(),
            get_sitemap=bound.get_sitemap(),
            inspect_url=bound.inspect_url(),
        )
        self._bound = bound

    async def aclose(self) -> None:
        await self._bound.aclose()


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind the Queries and renewable credentials of a named Dex Web connection."""
    return _ProjectConnection(_project_connection(project, connection_name, http_client))
