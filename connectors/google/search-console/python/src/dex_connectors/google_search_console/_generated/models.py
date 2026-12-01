# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetSiteInput selects one accessible Search Console property.
@dataclass(frozen=True, slots=True)
class GetSiteInput:
    # SiteURL is the exact URL-prefix or sc-domain property identifier.
    site_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteUrl'})


setattr(GetSiteInput, '__module__', 'dex_connectors.google_search_console.models')


# Site describes one Search Console property and the user's permission.
@dataclass(frozen=True, slots=True)
class Site:
    # SiteURL is a URL-prefix property or a sc-domain property identifier.
    site_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteUrl'})
    # PermissionLevel is the Google-issued permission for this user.
    permission_level: str = _dataclass_field(default='', metadata={'dex_json_name': 'permissionLevel'})


setattr(Site, '__module__', 'dex_connectors.google_search_console.models')


# QuerySearchAnalyticsInput selects search traffic rows for one date range.
@dataclass(frozen=True, slots=True)
class QuerySearchAnalyticsInput:
    # SiteURL is the exact property identifier from Search Console.
    site_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteUrl'})
    # StartDate is the inclusive YYYY-MM-DD Pacific date.
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate'})
    # EndDate is the inclusive YYYY-MM-DD Pacific date.
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})
    # Dimensions group rows, for example date, query, page, country, or device.
    dimensions: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # SearchType selects web, image, video, news, discover, or googleNews; blank uses web.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # RowLimit is 1 through 25000; zero uses Google's default.
    row_limit: int = _dataclass_field(default=0, metadata={'dex_json_name': 'rowLimit', 'dex_json_omit_default': True})
    # StartRow is the non-negative zero-based pagination offset.
    start_row: int = _dataclass_field(default=0, metadata={'dex_json_name': 'startRow', 'dex_json_omit_default': True})


setattr(QuerySearchAnalyticsInput, '__module__', 'dex_connectors.google_search_console.models')


# SearchAnalyticsRow is one group of search performance metrics.
@dataclass(frozen=True, slots=True)
class SearchAnalyticsRow:
    # Keys contain dimension values in request order.
    keys: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Clicks counts search result clicks.
    clicks: float = 0.0
    # Impressions counts search result impressions.
    impressions: float = 0.0
    # CTR is clicks divided by impressions.
    ctr: float = 0.0
    # Position is the average search result position.
    position: float = 0.0


setattr(SearchAnalyticsRow, '__module__', 'dex_connectors.google_search_console.models')


# SearchAnalyticsResult contains one bounded set of performance rows.
@dataclass(frozen=True, slots=True)
class SearchAnalyticsResult:
    # Rows are grouped search performance metrics.
    rows: tuple[SearchAnalyticsRow, ...] = ()
    # ResponseAggregationType identifies Google's aggregation mode.
    response_aggregation_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'responseAggregationType', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rows', _replace_nil_slices(self.rows, 1))


SearchAnalyticsResult.__annotations__['rows'] = tuple[SearchAnalyticsRow, ...] | None
SearchAnalyticsResult.__dataclass_fields__['rows'].type = tuple[SearchAnalyticsRow, ...] | None
setattr(SearchAnalyticsResult, '__module__', 'dex_connectors.google_search_console.models')


# ListSitemapsInput selects a property's sitemaps.
@dataclass(frozen=True, slots=True)
class ListSitemapsInput:
    # SiteURL is the exact Search Console property identifier.
    site_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteUrl'})
    # SitemapIndex optionally filters to children of this sitemap index URL.
    sitemap_index: str = _dataclass_field(default='', metadata={'dex_json_name': 'sitemapIndex', 'dex_json_omit_default': True})


setattr(ListSitemapsInput, '__module__', 'dex_connectors.google_search_console.models')


# Sitemap is a submitted sitemap's status metadata.
@dataclass(frozen=True, slots=True)
class Sitemap:
    # Path is the submitted sitemap URL.
    path: str = ''
    # Type is Google's sitemap type.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LastSubmitted is the provider's submission timestamp.
    last_submitted: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastSubmitted', 'dex_json_omit_default': True})
    # LastDownloaded is the provider's last download timestamp.
    last_downloaded: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastDownloaded', 'dex_json_omit_default': True})
    # IsPending indicates Google has not yet processed it.
    is_pending: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isPending', 'dex_json_omit_default': True})
    # IsSitemapsIndex indicates the sitemap is an index.
    is_sitemaps_index: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isSitemapsIndex', 'dex_json_omit_default': True})
    # Errors is the number of processing errors.
    errors: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Warnings is the number of processing warnings.
    warnings: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(Sitemap, '__module__', 'dex_connectors.google_search_console.models')


# SitemapsPage contains the returned sitemaps for one property.
@dataclass(frozen=True, slots=True)
class SitemapsPage:
    # Sitemaps are the submitted sitemaps.
    sitemaps: tuple[Sitemap, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sitemaps', _replace_nil_slices(self.sitemaps, 1))


SitemapsPage.__annotations__['sitemaps'] = tuple[Sitemap, ...] | None
SitemapsPage.__dataclass_fields__['sitemaps'].type = tuple[Sitemap, ...] | None
setattr(SitemapsPage, '__module__', 'dex_connectors.google_search_console.models')


# GetSitemapInput selects one submitted sitemap.
@dataclass(frozen=True, slots=True)
class GetSitemapInput:
    # SiteURL is the exact Search Console property identifier.
    site_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteUrl'})
    # FeedPath is the full submitted sitemap URL.
    feed_path: str = _dataclass_field(default='', metadata={'dex_json_name': 'feedPath'})


setattr(GetSitemapInput, '__module__', 'dex_connectors.google_search_console.models')


# InspectURLInput selects a page in one Search Console property.
@dataclass(frozen=True, slots=True)
class InspectURLInput:
    # SiteURL is the exact Search Console property identifier.
    site_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteUrl'})
    # InspectionURL is the full page URL under that property.
    inspection_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'inspectionUrl'})
    # LanguageCode is an optional BCP-47 translation language; blank uses English.
    language_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'languageCode', 'dex_json_omit_default': True})


setattr(InspectURLInput, '__module__', 'dex_connectors.google_search_console.models')


# IndexStatusResult is Google's indexed status for one page URL.
@dataclass(frozen=True, slots=True)
class IndexStatusResult:
    # Verdict summarizes whether the URL is indexed.
    verdict: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CoverageState describes Google's coverage result.
    coverage_state: str = _dataclass_field(default='', metadata={'dex_json_name': 'coverageState', 'dex_json_omit_default': True})
    # IndexingState describes indexing allowance.
    indexing_state: str = _dataclass_field(default='', metadata={'dex_json_name': 'indexingState', 'dex_json_omit_default': True})
    # PageFetchState describes Google's fetch result.
    page_fetch_state: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageFetchState', 'dex_json_omit_default': True})
    # LastCrawlTime is the provider's last crawl timestamp.
    last_crawl_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastCrawlTime', 'dex_json_omit_default': True})
    # GoogleCanonical is Google's selected canonical URL.
    google_canonical: str = _dataclass_field(default='', metadata={'dex_json_name': 'googleCanonical', 'dex_json_omit_default': True})
    # UserCanonical is the site's declared canonical URL.
    user_canonical: str = _dataclass_field(default='', metadata={'dex_json_name': 'userCanonical', 'dex_json_omit_default': True})


setattr(IndexStatusResult, '__module__', 'dex_connectors.google_search_console.models')


# URLInspectionResult contains Google's index status for a page.
@dataclass(frozen=True, slots=True)
class URLInspectionResult:
    # IndexStatusResult is the indexed status, when available.
    index_status_result: IndexStatusResult = _dataclass_field(default_factory=IndexStatusResult, metadata={'dex_json_name': 'indexStatusResult'})


setattr(URLInspectionResult, '__module__', 'dex_connectors.google_search_console.models')


# ListSitesInput requests properties visible to the connected Google user.
@dataclass(frozen=True, slots=True)
class ListSitesInput:
    pass


setattr(ListSitesInput, '__module__', 'dex_connectors.google_search_console.models')


# SitesPage contains the bounded set returned by Search Console.
@dataclass(frozen=True, slots=True)
class SitesPage:
    # Sites are the accessible Search Console properties.
    sites: tuple[Site, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sites', _replace_nil_slices(self.sites, 1))


SitesPage.__annotations__['sites'] = tuple[Site, ...] | None
SitesPage.__dataclass_fields__['sites'].type = tuple[Site, ...] | None
setattr(SitesPage, '__module__', 'dex_connectors.google_search_console.models')
