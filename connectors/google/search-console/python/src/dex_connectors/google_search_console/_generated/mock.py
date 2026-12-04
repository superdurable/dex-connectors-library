# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import GetSiteInput, GetSitemapInput, IndexStatusResult, InspectURLInput, ListSitemapsInput, ListSitesInput, QuerySearchAnalyticsInput, SearchAnalyticsResult, SearchAnalyticsRow, Site, Sitemap, SitemapsPage, SitesPage, URLInspectionResult
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_SITEMAP_DEFINITION, GET_SITE_DEFINITION, INSPECTED, INSPECT_URL_DEFINITION, INVALID_RESPONSE, LISTED, LIST_SITEMAPS_DEFINITION, LIST_SITES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, QUERIED, QUERY_SEARCH_ANALYTICS_DEFINITION

def get_site_found(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_site_found, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_site_not_found(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_site_not_found, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_site_provider_rejected(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_site_provider_rejected, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_site_invalid_response(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_site_invalid_response, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_site_defect(value: Site, failure: Failure | None = None) -> Case[Site]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_site_defect, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_site_retry(failure: Failure, after_seconds: float = 0) -> Case[Site]:
    return Case.retry(failure, after_seconds)

setattr(get_site_retry, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_site_found_default() -> Case[Site]:
    return Case.branch_result(FOUND, Site(site_url='sc-domain:example.com', permission_level='siteOwner'))

setattr(get_site_found_default, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def query_search_analytics_queried(value: SearchAnalyticsResult, failure: Failure | None = None) -> Case[SearchAnalyticsResult]:
    return Case.branch_result(QUERIED, value, failure)

setattr(query_search_analytics_queried, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def query_search_analytics_not_found(value: SearchAnalyticsResult, failure: Failure | None = None) -> Case[SearchAnalyticsResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(query_search_analytics_not_found, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def query_search_analytics_provider_rejected(value: SearchAnalyticsResult, failure: Failure | None = None) -> Case[SearchAnalyticsResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(query_search_analytics_provider_rejected, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def query_search_analytics_invalid_response(value: SearchAnalyticsResult, failure: Failure | None = None) -> Case[SearchAnalyticsResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(query_search_analytics_invalid_response, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def query_search_analytics_defect(value: SearchAnalyticsResult, failure: Failure | None = None) -> Case[SearchAnalyticsResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(query_search_analytics_defect, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def query_search_analytics_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchAnalyticsResult]:
    return Case.retry(failure, after_seconds)

setattr(query_search_analytics_retry, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def query_search_analytics_queried_default() -> Case[SearchAnalyticsResult]:
    return Case.branch_result(QUERIED, SearchAnalyticsResult(rows=(SearchAnalyticsRow(keys=('example',), clicks=5, impressions=100, ctr=0.05, position=3.2),), response_aggregation_type='byProperty'))

setattr(query_search_analytics_queried_default, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sitemaps_listed(value: SitemapsPage, failure: Failure | None = None) -> Case[SitemapsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sitemaps_listed, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sitemaps_not_found(value: SitemapsPage, failure: Failure | None = None) -> Case[SitemapsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_sitemaps_not_found, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sitemaps_provider_rejected(value: SitemapsPage, failure: Failure | None = None) -> Case[SitemapsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sitemaps_provider_rejected, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sitemaps_invalid_response(value: SitemapsPage, failure: Failure | None = None) -> Case[SitemapsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sitemaps_invalid_response, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sitemaps_defect(value: SitemapsPage, failure: Failure | None = None) -> Case[SitemapsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sitemaps_defect, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sitemaps_retry(failure: Failure, after_seconds: float = 0) -> Case[SitemapsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sitemaps_retry, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sitemaps_listed_default() -> Case[SitemapsPage]:
    return Case.branch_result(LISTED, SitemapsPage(sitemaps=(Sitemap(path='https://example.com/sitemap.xml', type='sitemap'),)))

setattr(list_sitemaps_listed_default, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_sitemap_found(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_sitemap_found, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_sitemap_not_found(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_sitemap_not_found, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_sitemap_provider_rejected(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_sitemap_provider_rejected, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_sitemap_invalid_response(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_sitemap_invalid_response, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_sitemap_defect(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_sitemap_defect, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_sitemap_retry(failure: Failure, after_seconds: float = 0) -> Case[Sitemap]:
    return Case.retry(failure, after_seconds)

setattr(get_sitemap_retry, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def get_sitemap_found_default() -> Case[Sitemap]:
    return Case.branch_result(FOUND, Sitemap(path='https://example.com/sitemap.xml', type='sitemap'))

setattr(get_sitemap_found_default, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def inspect_url_inspected(value: URLInspectionResult, failure: Failure | None = None) -> Case[URLInspectionResult]:
    return Case.branch_result(INSPECTED, value, failure)

setattr(inspect_url_inspected, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def inspect_url_not_found(value: URLInspectionResult, failure: Failure | None = None) -> Case[URLInspectionResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(inspect_url_not_found, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def inspect_url_provider_rejected(value: URLInspectionResult, failure: Failure | None = None) -> Case[URLInspectionResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(inspect_url_provider_rejected, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def inspect_url_invalid_response(value: URLInspectionResult, failure: Failure | None = None) -> Case[URLInspectionResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(inspect_url_invalid_response, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def inspect_url_defect(value: URLInspectionResult, failure: Failure | None = None) -> Case[URLInspectionResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(inspect_url_defect, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def inspect_url_retry(failure: Failure, after_seconds: float = 0) -> Case[URLInspectionResult]:
    return Case.retry(failure, after_seconds)

setattr(inspect_url_retry, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def inspect_url_inspected_default() -> Case[URLInspectionResult]:
    return Case.branch_result(INSPECTED, URLInspectionResult(index_status_result=IndexStatusResult(verdict='PASS', coverage_state='Submitted and indexed')))

setattr(inspect_url_inspected_default, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sites_listed(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_sites_listed, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sites_provider_rejected(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_sites_provider_rejected, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sites_invalid_response(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_sites_invalid_response, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sites_defect(value: SitesPage, failure: Failure | None = None) -> Case[SitesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_sites_defect, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sites_retry(failure: Failure, after_seconds: float = 0) -> Case[SitesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_sites_retry, '__module__', "dex_connectors.google_search_console.searchconsolemock")

def list_sites_listed_default() -> Case[SitesPage]:
    return Case.branch_result(LISTED, SitesPage(sites=(Site(site_url='sc-domain:example.com', permission_level='siteOwner'),)))

setattr(list_sites_listed_default, '__module__', "dex_connectors.google_search_console.searchconsolemock")


class Mock:

    def __init__(self, connection_name: str = "google-search-console") -> None:
        self.get_site_script: Query[GetSiteInput, Site] = Query(GET_SITE_DEFINITION)
        self.get_site_script.default(get_site_found_default())
        self.query_search_analytics_script: Query[QuerySearchAnalyticsInput, SearchAnalyticsResult] = Query(QUERY_SEARCH_ANALYTICS_DEFINITION)
        self.query_search_analytics_script.default(query_search_analytics_queried_default())
        self.list_sitemaps_script: Query[ListSitemapsInput, SitemapsPage] = Query(LIST_SITEMAPS_DEFINITION)
        self.list_sitemaps_script.default(list_sitemaps_listed_default())
        self.get_sitemap_script: Query[GetSitemapInput, Sitemap] = Query(GET_SITEMAP_DEFINITION)
        self.get_sitemap_script.default(get_sitemap_found_default())
        self.inspect_url_script: Query[InspectURLInput, URLInspectionResult] = Query(INSPECT_URL_DEFINITION)
        self.inspect_url_script.default(inspect_url_inspected_default())
        self.list_sites_script: Query[ListSitesInput, SitesPage] = Query(LIST_SITES_DEFINITION)
        self.list_sites_script.default(list_sites_listed_default())
        self._connection = new_connection_with_operations(
            get_site=self.get_site_script,
            query_search_analytics=self.query_search_analytics_script,
            list_sitemaps=self.list_sitemaps_script,
            get_sitemap=self.get_sitemap_script,
            inspect_url=self.inspect_url_script,
            list_sites=self.list_sites_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.google_search_console.searchconsolemock")

__all__ = [
    "Mock",
    "get_site_found",
    "get_site_not_found",
    "get_site_provider_rejected",
    "get_site_invalid_response",
    "get_site_defect",
    "get_site_retry",
    "get_site_found_default",
    "query_search_analytics_queried",
    "query_search_analytics_not_found",
    "query_search_analytics_provider_rejected",
    "query_search_analytics_invalid_response",
    "query_search_analytics_defect",
    "query_search_analytics_retry",
    "query_search_analytics_queried_default",
    "list_sitemaps_listed",
    "list_sitemaps_not_found",
    "list_sitemaps_provider_rejected",
    "list_sitemaps_invalid_response",
    "list_sitemaps_defect",
    "list_sitemaps_retry",
    "list_sitemaps_listed_default",
    "get_sitemap_found",
    "get_sitemap_not_found",
    "get_sitemap_provider_rejected",
    "get_sitemap_invalid_response",
    "get_sitemap_defect",
    "get_sitemap_retry",
    "get_sitemap_found_default",
    "inspect_url_inspected",
    "inspect_url_not_found",
    "inspect_url_provider_rejected",
    "inspect_url_invalid_response",
    "inspect_url_defect",
    "inspect_url_retry",
    "inspect_url_inspected_default",
    "list_sites_listed",
    "list_sites_provider_rejected",
    "list_sites_invalid_response",
    "list_sites_defect",
    "list_sites_retry",
    "list_sites_listed_default",
]
