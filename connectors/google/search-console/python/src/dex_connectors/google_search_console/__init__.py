# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Google Search Console operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    GetSiteInput,
    GetSitemapInput,
    IndexStatusResult,
    InspectURLInput,
    ListSitemapsInput,
    ListSitesInput,
    QuerySearchAnalyticsInput,
    SearchAnalyticsResult,
    SearchAnalyticsRow,
    Site,
    Sitemap,
    SitemapsPage,
    SitesPage,
    URLInspectionResult,
)
from .operations import ListSitesOperation
from .reads import (
    GetSitemapOperation,
    GetSiteOperation,
    InspectURLOperation,
    ListSitemapsOperation,
    QuerySearchAnalyticsOperation,
)
from .steps import (
    new_get_site_step,
    new_get_sitemap_step,
    new_inspect_url_step,
    new_list_sitemaps_step,
    new_list_sites_step,
    new_query_search_analytics_step,
)

__all__ = [
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetSiteInput",
    "GetSiteOperation",
    "GetSitemapInput",
    "GetSitemapOperation",
    "IndexStatusResult",
    "InspectURLInput",
    "InspectURLOperation",
    "ListSitemapsInput",
    "ListSitemapsOperation",
    "ListSitesInput",
    "ListSitesOperation",
    "QuerySearchAnalyticsInput",
    "QuerySearchAnalyticsOperation",
    "SearchAnalyticsResult",
    "SearchAnalyticsRow",
    "Site",
    "Sitemap",
    "SitemapsPage",
    "SitesPage",
    "URLInspectionResult",
    "new_connection",
    "new_connection_with_operations",
    "new_get_site_step",
    "new_get_sitemap_step",
    "new_inspect_url_step",
    "new_list_sitemaps_step",
    "new_list_sites_step",
    "new_project_connection",
    "new_query_search_analytics_step",
]
